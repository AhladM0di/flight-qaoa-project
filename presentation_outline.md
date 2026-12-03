# Presentation outline — 6 minutes, Parts A–C draft

1. **Problem (45 seconds):** six fictional flights, two windows, three flights each. Goal: separate conflicting pairs. Explain that the weights are synthetic.
2. **Graph (60 seconds):** show results/conflict_graph.png. Vertices are flights; weight 3 means a shared corridor and weight 2 a shared team. Walk through AQ101–AQ102 and AQ101–AQ104.
3. **Mathematics (60 seconds):** show C(x), explain the binary unequal-bit indicator, capacity, and residual conflict 24−C. Compare 000111 (cut 6) with 001110 (cut 18).
4. **Classical validation (60 seconds):** 64 assignments, 20 feasible, optimum 18. Show results/departure_allocation.png. Explain the triangle upper-bound proof and complementary solutions.
5. **QUBO and QAOA (90 seconds; partly pending):** explain the negative cut plus squared capacity penalty, the mapping (I−Z)/2, and the equality of all 64 QUBO/Hamiltonian energies. The circuit and p=1/p=2 experimental results remain pending; leave room for them after implementation.
6. **Limitations and conclusion (45 seconds):** toy weights, tiny noiseless problem, no quantum speedup claim. Current takeaway: exact classical ground truth is ready.

Likely question: Why are there multiple optima? Swapping labels never changes the cut, and this symmetric graph also permits three different optimal unlabeled partitions.

Likely question: Does an optimum remove every conflict? No: the two triangles cannot each have all three edges crossing a two-way cut. Six weight units remain.
