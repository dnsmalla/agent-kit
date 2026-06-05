---
description: 
globs: 
alwaysApply: true
---
# タスクルール

タスクを実行する際は必ず以下を守ること。

## ルール1
コード生成完了後は、以下のテストを実行しpassすることを確認。テストが失敗したらpassするまでコードを修正すること。

```
cd /home/tanigawa/work/hokuden_nw
source hokuden_nw_env/bin/activate
cd /home/tanigawa/work/hokuden_nw/renom-power-for-hokuden-network-weekly/app/job/logic/tests
pytest --log-cli-level=INFO -s -m "week and all"
```


## その他のルール
- クラスの実装継承は禁止とする。実装の共通化の際は移譲を用いる。
- クラスのinitで重い処理を実装しない。objectや値をattributeにセットするだけに留める。
- インスタンスはファクトリークラス/ファクトリーメソッド（create_instance()など）経由で生成する。
- インスタンス生成時のクラスの__init__()の引数は、クラスに必要な必要最低限の情報にとどめる。
- 不要な情報を含む大きなオブジェクトからインスタンスを生成する場合は、ファクトリークラス/ファクトリーメソッドには渡して良いが、ファクトリーの中で最低限のデータを取り出してinitに渡す。
- クラスのメソッドには各関数は@timerにより、処理の開始、終了、処理時間のログを残す。
    - コンポーネントレベルの上位の処理を実行するメソッドは、@timer(logger, "#")をつける
    - 通常のpublicメソッドは、@timer(logger, "=")をつける
    - 通常のprivateメソッドは、@timer(logger, "-")をつける