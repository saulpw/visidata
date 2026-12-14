import gzip
import tarfile
import zipfile

import pytest

import visidata
from visidata import vd
from visidata.errors import ExpectedException
from visidata.loaders.archive import TarSheet, ZipSheet


def _load(vs):
    vs.reload.__wrapped__(vs)
    return vs


def test_nested_tar_member_csv_gz(tmp_path, monkeypatch):  #3212
    member = tmp_path/'member'
    member.write_bytes(gzip.compress(b'a,b\n1,2\n3,4\n'))
    inner = tmp_path/'inner.tar'
    with tarfile.open(inner, 'w') as tf:
        tf.add(member, arcname='data.csv.gz')
    outer = tmp_path/'outer.tar.gz'
    with tarfile.open(outer, 'w:gz') as tf:
        tf.add(inner, arcname='inner.tar')

    with tarfile.open(inner, 'w') as tf:  # decoy in cwd with the inner tar's name
        tf.add(member, arcname='decoy.csv.gz')
    monkeypatch.chdir(tmp_path)

    ts = _load(TarSheet('outer', source=visidata.Path(str(outer))))
    inner_sheet = _load(ts.openRow(ts.rows[0]))
    assert [r.name for r in inner_sheet.rows] == ['data.csv.gz']

    vs = _load(inner_sheet.openRow(inner_sheet.rows[0]))
    assert [c.name for c in vs.visibleCols] == ['a', 'b']
    assert len(vs.rows) == 2



@pytest.fixture
def overwrite_n():
    vd.options.overwrite = 'n'
    yield
    vd.options.overwrite = 'c'


@pytest.mark.parametrize('member', ['existing.txt', '../existing.txt', 'sub/../existing.txt'])
def test_extract_zip_no_overwrite(tmp_path, monkeypatch, overwrite_n, member):
    monkeypatch.setattr(vd, 'execAsync', lambda func, *args, sheet=None, **kwargs: func(*args, **kwargs))
    dest = tmp_path/'dest'
    dest.mkdir()
    (dest/'existing.txt').write_bytes(b'sentinel\n')
    with zipfile.ZipFile(tmp_path/'in.zip', 'w') as zf:
        zf.writestr(member, b'ZIP content\n')
        zf.writestr('new.txt', b'new\n')
    vs = _load(ZipSheet('in', source=visidata.Path(str(tmp_path/'in.zip'))))
    vs.extract(vs.rows[1], path=visidata.Path(str(dest)))
    assert (dest/'new.txt').read_bytes() == b'new\n'
    with pytest.raises(ExpectedException):
        vs.extract(vs.rows[0], path=visidata.Path(str(dest)))
    assert (dest/'existing.txt').read_bytes() == b'sentinel\n'
    assert not (dest/'sub').exists()


@pytest.mark.parametrize('unsafe', [False, True])
def test_sysopen_zip_member_opens_temp_copy(tmp_path, monkeypatch, unsafe):
    victim = tmp_path/'victim.txt'
    victim.write_bytes(b'ORIGINAL\n')
    member = str(victim) if unsafe else 'normal.txt'
    with zipfile.ZipFile(tmp_path/'in.zip', 'w') as zf:
        zf.writestr(member, b'ZIP content\n')
    opened = []
    def editor(path):
        opened.append((str(path), open(path).read()))
        with open(path, 'a') as fp:
            fp.write('EDITED\n')
    monkeypatch.setattr(vd, 'launchEditor', editor)
    vs = _load(ZipSheet('in', source=visidata.Path(str(tmp_path/'in.zip'))))
    if unsafe:
        with pytest.raises(ExpectedException):
            vs.sysopen_row(vs.rows[0])
        assert opened == []
    else:
        vs.sysopen_row(vs.rows[0])
        assert len(opened) == 1 and opened[0][1] == 'ZIP content\n'
        assert not opened[0][0].startswith(str(tmp_path))
    assert victim.read_bytes() == b'ORIGINAL\n'
