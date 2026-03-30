import numpy as np
from scipy.signal import butter,filtfilt
from sklearn.preprocessing import StandardScaler
import joblib
import os

def noise_filter(signal , lowcut=0.67 , highcut = 3.0 , fs = 25 , order = 2):
    nyq  = 0.5*fs    # maximum frequnecy that can be represented accurately 
    low = lowcut/nyq
    high = highcut/nyq
    b ,a = butter(order , [low,high],btype='band')
    return filtfilt(b,a,signal)

def rmssd(rr_intervals):
    if len(rr_intervals)<2:
        return 0.0
    diffs = np.diff(rr_intervals)
    return float(np.sqrt(np.mean(diffs**2)))

def estimated_bp(hr_ar , spo2_ar):
    hr = np.array(hr_ar)
    spo2= np.array(spo2_ar)
    return (120 + (hr - 70) * 0.5 - (spo2 - 98) * 2).tolist()

def extracted_features(hr , spo2 , temp , gyro, sweat):
    bp = estimated_bp(hr, spo2)
    hr_clean = noise_filter(np.array(hr))
    rr_interval = 60000/(hr_clean+ 1e-6)

    features = [
        np.mean(hr_clean),
        rmssd(rr_interval),
        np.min(spo2),
        np.mean(spo2),
        np.mean(temp),
        np.max(temp) - np.min(temp),
        np.sqrt(np.mean(np.array(gyro)**2)),
        float(np.sum(np.diff(np.array(hr))>5)),
        np.mean(sweat),
        np.max(sweat) - np.min(sweat),
        np.mean(bp),
        np.max(bp) - np.min(bp)
        ]
    return np.array(features)

SCALER_DIR = "Scalers"
os.makedirs(SCALER_DIR , exist_ok=True)

def noormalize_features(features , pid):
    scaler = load_scaler(pid)
    if scaler is None:
        return features
    return scaler.transform([features])[0]

def load_scaler(pid):
    path = f"{SCALER_DIR}/scaler_{pid}.pkl"
    if os.path.exists(path):
        return joblib.load(path)
    return None

def save_scaler(scaler,pid):
    joblib.dump(scaler, f"{SCALER_DIR}/scaler_{pid}.pkl")



# if __name__ == "__main__":
#     # Simulate 30 seconds of sensor data (30 samples at 1/sec)
#     fake_hr   = [75 + np.random.randn() * 3 for _ in range(30)]
#     fake_spo2 = [98 + np.random.randn() * 0.5 for _ in range(30)]
#     fake_temp = [36.5 + np.random.randn() * 0.1 for _ in range(30)]
#     fake_gyro = [np.random.randn() * 0.1 for _ in range(30)]
#     fake_sweat = [2.0 + np.random.randn() * 0.3 for _ in range(30)]
#     fake_bp = [120 + np.random.randn() * 5 for _ in range(30)]

#     feats = extracted_features(fake_hr, fake_spo2, fake_temp, fake_gyro, fake_sweat, fake_bp)
#     print("Extracted features:", feats)
#     print("Feature count:", len(feats))  
