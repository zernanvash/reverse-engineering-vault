# Approach 01 — Z3 MLP Constraint Solver

**Slug**: z3_mlp_solver
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, Z3

---

## Evidence Basis

- Dense function at 0x1309: int8 weights × int64 inputs + int32 biases = int64 outputs
- Leaky ReLU at 0x1acb: x >= 0 ? x : 2*x
- ECHO_S at 0x5060: 8 x int64 target values

## Strategy

Model MLP as Z3 Int constraints. Solved in 0.4s.

## Result

Inputs: [83, 97, 108, 116, 67, 114, 119, 110]
Flag: HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}
