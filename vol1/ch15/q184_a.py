from concurrent.futures import ProcessPoolExecutor
import pickle

def square(x):                       # module-level: picklable
    return x * x

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2) as ex:
        print(list(ex.map(square, range(6))))

    try:
        pickle.dumps(lambda x: x * x)   # what a pool must do
    except (pickle.PicklingError, AttributeError) as exc:
        print("cannot pickle a lambda:", type(exc).__name__)

    big = list(range(1_000_000))
    payload = len(pickle.dumps(big))
    print(f"sending 1M ints costs {payload / 1e6:.1f} MB "
          f"of pickled data per call")
