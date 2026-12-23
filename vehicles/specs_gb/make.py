"""Builds the British model data in parallel.  python vehicles/specs_gb/make.py [id ...]   (no id: everything)"""
import importlib, pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
FAMILIES = ["wheels_gb", "cars_gb", "light_gb", "trucks_gb", "buses_gb", "bikes_gb", "tractors_gb", "trailers_gb"]


def catalogue():
    out = {}
    for f in FAMILIES:
        if (pathlib.Path(__file__).parent / f"{f}.py").exists():
            for i in importlib.import_module(f).W:
                out[i] = f
    return out


def job(a):
    i, f = a
    try:
        return i, importlib.import_module(f).build(i).stats(), None
    except BaseException as e:
        import traceback
        return i, None, " | ".join(x.strip().replace("\n", " ")[-150:] for x in traceback.format_exception(e)[-3:])


if __name__ == "__main__":
    t = time.time()
    cat = catalogue()
    ids = [i for i in cat if not sys.argv[1:] or i in sys.argv[1:] or cat[i] in sys.argv[1:]]
    bad = 0
    with ProcessPoolExecutor(8) as ex:
        for i, s, err in ex.map(job, [(i, cat[i]) for i in ids]):
            if err:
                bad += 1
                print("FAILED", i, err)
            elif len(ids) < 40:
                print(i, *s)
    print(f"{len(ids)} models, {bad} failed, {time.time() - t:.1f} s")
    sys.exit(bool(bad))
