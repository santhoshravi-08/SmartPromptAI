import time

from src.preprocessing import prompt_analyzer as a

prompt = "Explain " * 1200 + "\ndone"

for func in (
    a.extract_role,
    a.extract_context,
    a.extract_task,
    a.extract_constraints,
    a.extract_output_format,
):
    start = time.perf_counter()
    func(prompt)
    print(func.__name__, round(time.perf_counter() - start, 2), "seconds")
