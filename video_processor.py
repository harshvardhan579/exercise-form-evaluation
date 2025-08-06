import cv2
import mediapipe as mp
from utils import calculate_angle
import config
from db import save_session

class DummyClassifier:
    def predict(self, angles):
        return "correct"

global_classifier = DummyClassifier()

class DummyAgent:
    def select_action(self, state):
        return "maintain_form"

global_agent = DummyAgent()

def process_video(video_path: str, exercise: str) -> dict:
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    PoseLM = mp_pose.PoseLandmark
    if exercise == "squat":
        lm1, lm2, lm3 = PoseLM.LEFT_HIP, PoseLM.LEFT_KNEE, PoseLM.LEFT_ANKLE
        threshold = config.SQUAT_KNEE_THRESHOLD
        check_torso = False
    elif exercise == "bicep":
        lm1, lm2, lm3 = PoseLM.RIGHT_SHOULDER, PoseLM.RIGHT_ELBOW, PoseLM.RIGHT_WRIST
        torso_a, torso_b, torso_c = PoseLM.RIGHT_HIP, PoseLM.RIGHT_SHOULDER, PoseLM.RIGHT_ELBOW
        threshold = config.BICEP_ELBOW_THRESHOLD
        check_torso = True
    else:
        return {"error": f"Unsupported exercise '{exercise}'"}

    cap = cv2.VideoCapture(video_path)
    angles = []
    torso_angles = []
    min_angle = float('inf')
    min_frame = 0
    coords = {}
    min_torso = None
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)
        if not results.pose_landmarks:
            frame_idx += 1
            continue
        lm = results.pose_landmarks.landmark
        p1 = (lm[lm1.value].x, lm[lm1.value].y)
        p2 = (lm[lm2.value].x, lm[lm2.value].y)
        p3 = (lm[lm3.value].x, lm[lm3.value].y)
        angle = calculate_angle(p1, p2, p3)
        angles.append(angle)
        if check_torso:
            ta = (lm[torso_a.value].x, lm[torso_a.value].y)
            tb = (lm[torso_b.value].x, lm[torso_b.value].y)
            tc = (lm[torso_c.value].x, lm[torso_c.value].y)
            torso_angle = calculate_angle(ta, tb, tc)
            torso_angles.append(torso_angle)
        else:
            torso_angle = None
        if angle < min_angle:
            min_angle = angle
            min_frame = frame_idx
            coords = {'p1': p1, 'p2': p2, 'p3': p3}
            if check_torso:
                coords.update({'ta': ta, 'tb': tb, 'tc': tc})
                min_torso = torso_angle
        frame_idx += 1
    cap.release()
    pose.close()

    if not angles:
        return {"error": "No valid frames"}

    ml_pred = global_classifier.predict(angles)
    rl_action = global_agent.select_action(angles[-5:]) if len(angles) >= 5 else None

    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, min_frame)
    ret, frame = cap.read()
    screenshot = None
    if ret:
        h, w, _ = frame.shape
        def px(pt): return (int(pt[0]*w), int(pt[1]*h))
        pt1, pt2, pt3 = px(coords['p1']), px(coords['p2']), px(coords['p3'])
        cv2.line(frame, pt1, pt2, (0,255,0), 3)
        cv2.line(frame, pt3, pt2, (0,255,0), 3)
        cv2.putText(frame, f"{min_angle:.1f}°", (pt2[0]+10, pt2[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
        if check_torso:
            ta_px, tb_px, tc_px = px(coords['ta']), px(coords['tb']), px(coords['tc'])
            cv2.line(frame, ta_px, tb_px, (255,0,0), 3)
            cv2.line(frame, tc_px, tb_px, (255,0,0), 3)
            cv2.putText(frame, f"{min_torso:.1f}°", (tb_px[0]+10, tb_px[1]+30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)
        screenshot = f"deepest_{exercise}.png"
        cv2.imwrite(screenshot, frame)
    cap.release()

    msgs = []
    if min_angle < threshold:
        msgs.append(f"Primary OK ({min_angle:.1f}° ≤ {threshold}°)")
    else:
        msgs.append(f"Primary high ({min_angle:.1f}° > {threshold}°)")
    if check_torso and min_torso is not None:
        if min_torso < config.BICEP_TORSO_THRESHOLD:
            msgs.append(f"Torso OK ({min_torso:.1f}°)" )
        else:
            msgs.append(f"Torso high ({min_torso:.1f}° > {config.BICEP_TORSO_THRESHOLD}°)")
    feedback = ' | '.join(msgs)

    save_session(exercise, min_angle, min_torso, feedback)

    return {
        'min_angle': min_angle,
        **({'torso_angle': min_torso} if check_torso else {}),
        'ml_prediction': ml_pred,
        'rl_action': rl_action,
        'feedback': feedback,
        'screenshot_path': screenshot
    }