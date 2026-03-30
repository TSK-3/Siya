"""
LSTM Model Loader & Predictor
Loads the trained model weights and scaler, provides predict() for inference.
"""
import os
import logging
import numpy as np
import torch
import torch.nn as nn
import joblib

logger = logging.getLogger(__name__)

# ── LSTM Architecture (must match model/train.py exactly) ──────────────

class LSTM_model(nn.Module):
    def __init__(self, input_size=6, hidden1=64, hidden2=32, n_class=4):
        super(LSTM_model, self).__init__()
        self.lstm1 = nn.LSTM(input_size, hidden1, batch_first=True)
        self.dp1 = nn.Dropout(0.3)
        self.lstm2 = nn.LSTM(hidden1, hidden2, batch_first=True)
        self.dp2 = nn.Dropout(0.3)
        self.fc = nn.Linear(hidden2, n_class)

    def forward(self, X):
        out1, _ = self.lstm1(X)
        out1 = self.dp1(out1)
        out2, _ = self.lstm2(out1)
        out2 = self.dp2(out2)
        last_step = out2[:, -1, :]
        logits = self.fc(last_step)
        return logits


# ── Class labels ───────────────────────────────────────────────────────

CLASSES = {
    0: 'Normal',
    1: 'Intoxication',
    2: 'Withdrawal',
    3: 'Overdose'
}

# ── Load model and scaler at import time ───────────────────────────────

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model')
MODEL_PATH = os.path.join(MODEL_DIR, 'model.pth')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')

_model = None
_scaler = None
_model_loaded = False


def _load_model():
    """Load model weights and scaler. Called lazily on first predict()."""
    global _model, _scaler, _model_loaded

    if _model_loaded:
        return

    try:
        # Load scaler
        if os.path.exists(SCALER_PATH):
            _scaler = joblib.load(SCALER_PATH)
            logger.info(f"Scaler loaded from {SCALER_PATH}")
        else:
            logger.warning(f"Scaler not found at {SCALER_PATH}")

        # Load model
        if os.path.exists(MODEL_PATH):
            _model = LSTM_model(input_size=6)
            _model.load_state_dict(torch.load(MODEL_PATH, map_location=torch.device('cpu'), weights_only=True))
            _model.eval()
            logger.info(f"LSTM model loaded from {MODEL_PATH}")
        else:
            logger.warning(f"Model not found at {MODEL_PATH}")

        _model_loaded = True

    except Exception as e:
        logger.error(f"Failed to load ML model: {e}")
        _model_loaded = True  # Don't retry on every call


def predict(sequence: np.ndarray):
    """
    Run LSTM inference on a (30, 6) sequence.

    Args:
        sequence: numpy array of shape (30, 6) with columns
                  [hr, spo2, temp, tremor/gyro, sweat, bp]

    Returns:
        (predicted_class: int, probabilities: list[float], class_name: str)
        or (0, [1,0,0,0], 'Normal') if model unavailable
    """
    _load_model()

    if _model is None:
        logger.warning("ML model not available, defaulting to Normal")
        return 0, [1.0, 0.0, 0.0, 0.0], 'Normal'

    try:
        # Scale the sequence: reshape (30, 6) -> (180, 6) flat, scale, reshape back
        seq = sequence.astype(np.float32)
        if _scaler is not None:
            n_timesteps, n_features = seq.shape
            seq = _scaler.transform(seq.reshape(-1, n_features)).reshape(n_timesteps, n_features)

        # Convert to tensor: (1, 30, 6)
        tensor = torch.tensor(seq, dtype=torch.float32).unsqueeze(0)

        with torch.no_grad():
            logits = _model(tensor)
            probs = torch.softmax(logits, dim=1).squeeze().numpy()
            predicted_class = int(torch.argmax(logits, dim=1).item())

        class_name = CLASSES.get(predicted_class, 'Unknown')
        logger.debug(f"LSTM prediction: {class_name} (class {predicted_class}), probs={probs}")

        return predicted_class, probs.tolist(), class_name

    except Exception as e:
        logger.error(f"LSTM prediction failed: {e}")
        return 0, [1.0, 0.0, 0.0, 0.0], 'Normal'
