import statistics
import sys
import threading
import time

def iterative_factorial(n: int) -> int:
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def recursive_factorial(n: int) -> int:
    if n <= 1:
        return 1
    return n * recursive_factorial(n - 1)

ALGORITMA = {
    "Iterative": iterative_factorial,
    "Recursive": recursive_factorial
}

def measure_time(function, n: int, revision: int = 5) -> float:
    call = max(1, 20000 // max(n,1))
    result = []
    for _ in range(revision):
        start = time.perf_counter()
        for _ in range(call):
            function(n)
        finished = time.perf_counter()
        result.append((finished - start) / call)
    return statistics.median(result) * 1000

def _experiment(size, options, revision):
    line = []
    for n in size:
        if (set(options) == {"Iterative", "Recursive"}
                and iterative_factorial(n) != recursive_factorial(n)):
            raise ValueError(f"Iterative and recursive results differ in n={n}")
        data = {"n": n}
        for name in options:
            data[f"{name} (ms)"] = measure_time(ALGORITMA[name], n, revision)
        line.append(data)
    return line

def run_experiment(size, options, revision=5):
    if not size:
        return []

    sys.setrecursionlimit(max(sys.getrecursionlimit(), max(size) + 1000))
    container = {}

    def target():
        try:
            container["result"] = _experiment(size, options, revision)
        except BaseException as error:
            container["error"] = error

    thread = None
    for mb in (256, 128, 64, 32, 16):
        try:
            threading.stack_size(mb * 1024 * 1024)
            thread = threading.Thread(target=target)
            thread.start()
            break
        except (ValueError, RuntimeError):
            thread = None
    threading.stack_size(0)
    if thread is None:
        raise RuntimeError("Unable to create a thread with sufficient stack size")
    thread.join()

    if "error" in container:
        raise container["error"]
    return container["result"]

if __name__ == "__main__":
    for value in (0, 5, 10):
        print(value, iterative_factorial(value), recursive_factorial(value))
    for line in run_experiment([1, 100, 1000, 10000], ["Iterative", "Recursive"]):
        print(line)


