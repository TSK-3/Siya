# app/anomaly.py
# PLACEHOLDER — replace with real model after teammate pushes ml branch

async def score_reading(payload, baseline):
    # Temporary: simple Z-score only until model.h5 is available
    def zscore(val, mean, std):
        if std < 0.001: std = 0.001
        return abs(val - mean) / std

    hr_z     = zscore(payload.hr,          baseline.hr_mean,     baseline.hr_std)
    spo2_z   = zscore(payload.spo2,        baseline.spo2_mean,   baseline.spo2_std)
    temp_z   = zscore(payload.temperature, baseline.temp_mean,   baseline.temp_std)
    tremor_z = zscore(payload.tremor,      baseline.tremor_mean, baseline.tremor_std)

    weighted = (hr_z * 0.25 + spo2_z * 0.35 + temp_z * 0.20 + tremor_z * 0.20)
    score = float(min(weighted / 3.0 * 100, 100))
    is_anomaly = score >= 60.0

    return score, is_anomaly