

---

### 3. Push & Submit Commands

Run these commands from your terminal once both files are inside `arc-agi-3-kernel/`:

```bash
# 1. Push and execute the notebook/script on Kaggle
kaggle kernels push -p ./arc-agi-3-kernel

# 2. Check execution status until complete
kaggle kernels status auraecosystem/arc-agi-3-agent

# 3. Submit the generated parquet output to the competition
kaggle competitions submit \
  -c arc-prize-2026-arc-agi-3 \
  -f submission.parquet \
  -k auraecosystem/arc-agi-3-agent \
  -v 1 \
  -m "Object-centric delta tracking + BFS frontier planner"
