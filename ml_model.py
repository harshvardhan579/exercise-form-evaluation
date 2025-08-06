import torch

class ExerciseClassifier:
    def __init__(self, model_path: str = None):
        self.model = None
        if model_path:
            self.model = torch.load(model_path)
            self.model.eval()

    def predict(self, angles_sequence):
        avg = sum(angles_sequence) / len(angles_sequence)
        return "correct" if avg < 100 else "needs_adjustment"