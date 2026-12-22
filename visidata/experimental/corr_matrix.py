'''
Pairwise Pearson correlation matrix for numeric columns.  Requires numpy.

.visidatarc: `import visidata.experimental.corr_matrix`
'''

from visidata import vd, Sheet, ColumnAttr, AttrDict


@Sheet.api
def corr_matrix(sheet, cols=None):
    '''Push a correlation matrix sheet for the given columns (default: all numeric).'''
    import numpy as np

    if cols is None:
        cols = [c for c in sheet.columns if vd.isNumeric(c)]

    if len(cols) < 2:
        vd.fail('need at least 2 numeric columns')

    cnames = [c.name for c in cols]
    N = min(len(sheet.rows), 50000)
    rows = sheet.rows[:N]

    data = np.array([
        [c.getTypedValue(r) or 0 for r in rows]
        for c in cols
    ], dtype=float)

    corr = np.corrcoef(data)

    pairs = [
        AttrDict(C1=cnames[i], C2=cnames[j],
                 correlation=round(float(corr[i, j]), 4))
        for i in range(len(cnames))
        for j in range(len(cnames))
    ]

    s = Sheet('corr_pairs', rows=pairs, columns=[
        ColumnAttr('C1'),
        ColumnAttr('C2'),
        ColumnAttr('correlation', type=float),
    ])
    vd.push(s)
    vd.status(f'correlation matrix for {len(cnames)} columns ({N} rows sampled)')


Sheet.addCommand('', 'correlation-matrix', 'corr_matrix()', 'push pairwise Pearson correlation matrix for all numeric columns')
