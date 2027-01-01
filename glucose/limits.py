"""Every number a requirement quotes lives here, once."""

SAMPLE_MINUTES = 5        # one sensor reading every 5 minutes
LOW_MGDL = 70             # placeholder teaching threshold, not clinical guidance
DEADLINE_SAMPLES = 4      # alarm no later than 4 samples (20 minutes) after the true crossing
FILTER_LAG_MAX = 2.0      # smoothing may delay a ramp by at most 2 samples
SPIKE_RESIDUAL_MAX = 10   # a one-sample spike must shrink to under 10 mg/dL
FROZEN_RUN = 6            # the 6th identical reading in a row counts as frozen
FAULT_AFTER = 3           # 3 bad samples in a row make a sensor fault
MISS_RATE_MAX = 0.02      # share of real lows that may miss the deadline
FALSE_RATE_MAX = 0.01     # share of low-free runs that may raise a LOW alarm
UNANNOUNCED_MAX = 0.04  # share of real lows that may miss the deadline with no sensor-fault alert
