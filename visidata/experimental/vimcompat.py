"""Additional vim-like bindings for Visidata

Enable in .visidatarc with `import visidata.experimental.vimcompat`.
"""

from visidata import BaseSheet

# Jump to first row and column with 'go'
BaseSheet.bindkey('go', 'go-home')

# standard half-page movement
BaseSheet.unbindkey('Ctrl+D')  #3279
BaseSheet.bindkey('gCtrl+D', 'save-cmdlog')
BaseSheet.bindkey('Ctrl+D', 'go-pagedown-half')
BaseSheet.bindkey('Ctrl+U', 'go-pageup-half')
