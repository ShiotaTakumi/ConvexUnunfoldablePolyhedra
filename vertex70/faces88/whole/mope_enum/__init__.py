"""回転展開の一般化による MOPE（重なる極小部分展開）の列挙の、Python 側（厳密な判定と出力）。

  field.py      平方根を添加した体の厳密な演算
  polyhedron.py 多面体（有理数の座標、C++ と同じ番号づけ）
  unfolding.py  部分展開の厳密な配置（区間 + 必要なら厳密）
  judge.py      2 面の重なりの厳密な判定、証拠点、MOPE の証明
  certify.py    C++ の候補を証明し、結果（MOPE の一覧、ZDD 用のファイル）を書く
  exhaustive.py すべての単純な道を厳密に判定し、見落としがないことを確かめる
  legacy.py     既存の python/mope.py の結果と突き合わせる
  inputs.py     対象の多面体の入力を作る
  run.py        一連の処理をまとめて実行する
"""

import os as _os
import sys as _sys

# python/ の中のモジュール（paths.py など）を import できるようにする
_PY = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
if _PY not in _sys.path:
    _sys.path.insert(0, _PY)
