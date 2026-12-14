import pickle

import pytest

from visidata import Path, vd

pd = pytest.importorskip('pandas')

called = []


def mark():
    called.append(True)


class Marker:
    def __reduce__(self):
        return (mark, ())


@pytest.fixture
def probe(tmp_path):
    p = tmp_path/'probe.pickle'
    with open(p, 'wb') as fp:
        pickle.dump(Marker(), fp)
    called.clear()
    return Path(p)


def test_pickle_refused_by_default(probe):
    vs = vd.openPath(probe)
    with pytest.raises(Exception):
        vs.reload.__wrapped__(vs)
    assert not called


@pytest.mark.parametrize('optname', ['allow_code', 'pandas_allow_pickle'])
def test_pickle_runs_when_allowed(probe, optname):
    vd.options[optname] = True
    try:
        vs = vd.openPath(probe)
        with pytest.raises(Exception):
            vs.reload.__wrapped__(vs)
        assert called
    finally:
        vd.options[optname] = False
