import duckdb
import numpy as np
from scipy.stats import norm

con = duckdb.connect("data/clickstream.db")

# Query session-level checkout conversions by A/B group
df = con.execute("""
    SELECT
        ab_group,
        COUNT(DISTINCT CASE WHEN event_type = 'begin_checkout' THEN session_id END) AS checkouts,
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases
    FROM events
    GROUP BY ab_group
    ORDER BY ab_group;
""").df()

con.close()

control = df[df["ab_group"] == "control"].iloc[0]
variant = df[df["ab_group"] == "variant"].iloc[0]

n_c, x_c = int(control["checkouts"]), int(control["purchases"])
n_v, x_v = int(variant["checkouts"]), int(variant["purchases"])

p_c = x_c / n_c
p_v = x_v / n_v
diff = p_v - p_c
relative_lift = (diff / p_c) * 100

# Two-proportion Z-test (pooled standard error)
p_pool = (x_c + x_v) / (n_c + n_v)
se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / n_c + 1 / n_v))
z_stat = diff / se_pool
p_value = 2 * (1 - norm.cdf(abs(z_stat)))

# 95% Confidence Interval (unpooled standard error)
se_diff = np.sqrt((p_c * (1 - p_c) / n_c) + (p_v * (1 - p_v) / n_v))
ci_low = diff - 1.96 * se_diff
ci_high = diff + 1.96 * se_diff

print("=== A/B Test: Checkout Conversion (Control vs. Variant) ===")
print(f"Control: {x_c:,} / {n_c:,} checkouts converted ({p_c * 100:.2f}%)")
print(f"Variant: {x_v:,} / {n_v:,} checkouts converted ({p_v * 100:.2f}%)")
print(f"\nAbsolute Lift: {diff * 100:+.2f} percentage points")
print(f"Relative Lift: {relative_lift:+.2f}%")
print(f"95% CI:        [{ci_low * 100:+.2f}%, {ci_high * 100:+.2f}%]")
print(f"Z-statistic:   {z_stat:.4f}")
print(f"P-value:       {p_value:.6f}")

if p_value < 0.05:
    print("\nConclusion: STATISTICALLY SIGNIFICANT (p < 0.05) — Variant improved checkout conversion.")
else:
    print("\nConclusion: NOT statistically significant (p >= 0.05) — Insufficient evidence of improvement.")