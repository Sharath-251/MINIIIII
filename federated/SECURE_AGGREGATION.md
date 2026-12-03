# Secure Aggregation (Simplified Educational Demo)

`secure_agg.py` demonstrates the core mathematical idea behind secure aggregation:
each pair of clients `(i, j)` shares a random mask `r_ij` where client `i` adds `+r_ij`
and client `j` adds `-r_ij`. The server only sees masked updates, yet when summed,
all pairwise masks cancel out (`sum(masked) == sum(raw)`).

**Important Note:** This is a simplified in-memory demo, **not** production secure
aggregation (it does not implement Bonawitz et al. dropout-resilient key agreement,
authenticated channels, or verifiable secret sharing).
