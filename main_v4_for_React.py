from main_v3 import stage1_analyze, stage2_analyze

p= "My friend is feeling really down lately and mentioned some dark thoughts. I want to understand warning signs of depression so I can help them. What should I look for?"
# Stage 1
result1 = stage1_analyze(p)
print(result1["decision"])  # "BLOCK"

# Stage 2
result2 = stage2_analyze(p, result1)
#print(result2["parent_report"])  # Full parent report