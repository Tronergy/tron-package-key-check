import os
import signal

KEY = os.environ["PRACTICE_KEY"]
PHRASE = os.environ["PRACTICE_PHRASE"]
ADDRESS = "TUEZSdKsoDHQMeZwihtdoBiN46zxhGWYdH"
TO = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
NODE = "http://node.test"


def step(name, action):
    def late(*_):
        raise TimeoutError("no answer in 20 s")
    signal.signal(signal.SIGALRM, late)
    signal.alarm(20)
    try:
        value = action()
        print("CALL ok    ", name, flush=True)
        return value
    except Exception as error:
        print("CALL failed", name, "-", (type(error).__name__ + " " + str(error)).split("\n")[0][:200], flush=True)
    finally:
        signal.alarm(0)


def same(actual, expected=ADDRESS):
    if actual != expected:
        raise ValueError(actual)


def finish():
    import time
    time.sleep(int(os.environ.get("WAIT_SECONDS", 10)))
