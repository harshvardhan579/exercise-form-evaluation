import numpy as np

def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    ba = a - b
    bc = c - b
    cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    cosine = np.clip(cosine, -1.0, 1.0)
    angle = np.arccos(cosine)
    return np.degrees(angle)


def smooth_angles(angles, window_size=5):
    smoothed = []
    for i in range(len(angles)):
        start = max(0, i - window_size + 1)
        window = angles[start:i+1]
        smoothed.append(sum(window) / len(window))
    return smoothed