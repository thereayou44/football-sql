import time

class Timer:
    def __enter__(self):
        self.t1 = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.t2 = time.perf_counter()
        print(f"Прошло {self.t2 - self.t1:.4f} секунд")


if __name__ == '__main__':
    with Timer():
        time.sleep(1)