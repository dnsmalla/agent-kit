---
description: 
globs: 
alwaysApply: true
---
# ロジックアーキテクチャー設計方針

- 本ファイルの記載は、リファクタリング後の新しいロジックアーキテクチャーデザイン方針です。
- 以下のディレクトリ配下のコードに適用されます。
- renom-power-for-hokuden-network-weekly/app/job/logic/engine/plan_daily_new_kyuden/

- リファクタリング前の現行コードは以下であり、このディレクトリ配下のコードには適用されません。
- renom-power-for-hokuden-network-weekly/app/job/logic/engine/plan_daily/


## やりたいこと

- 何がどこにあるかのルールを明確にして、探しやすくする
- 何をどこに作るかのルールを明確にして、作りやすくする
- データの流れの可読性を上げる
- 依存を切り離して、変更しやすくする
- 将来の変更に備えて、変更しやすくする

## 設計方針

- コンポーネント構成の改善（拡張性と依存方向）
  - 責務で分離
    - pipeline: 全体処理フローの制御。複数のprocessから構成される。
    - process_conponents: processの詳細を実装
    - modelers: modeler(pyomoなど)依存の実装を集約。制約式、block、modelなど。
    - domain: modelerに依存しないドメインロジック。ドメイン固定値、特性値定義、optjob制御など。
    - common: 全体で共通に使われるコード。どのコンポーネントに依存しない。データ定義やconfigなど。
  - 依存方向の明確化
    - 依存方向: pipeline → process_conponents → modelers → domain → common
    - process間やstep間で依存させず、dto経由でやり取りさせる
  - 変更の理由で分離
    - modeler変更の可能性:
      - pyomo依存をmodelersに集約
      - steps_processはmodelerに依存しない抽象的な全体制御のみ
      - modeler毎でinfeasibleのエラーハンドリングの振る舞いは変えられるようにする（IISが実行できたりできなかったり）
    - 処理の追加やmodel分割の可能性:
      - 複数のstepに分けstepを追加可能とする。step間の連携はdto経由にして依存を分離。
    - step間で差分発生の可能性:
      - modelerでは、modeling/でstepを構成する実装の部品を実装して、steps/で部品を組み合わせてstepを作る。step間で過度な共通化はしない。
      - process_conpornentsのstepは抽象的な処理だけ、modelerで具体的なstepを構築
    - 入力ファイルの仕様変更:
      - input_processにファイル都合を集約。stepとの連携はdto経由にして依存を分離。
    - model入力の仕様変更可能性:
      - モデル都合の入力はcommon/dtoに集約。
    - ec2/optjobの変更の可能性:
      - pyomoに依存しないためcommon/serviceにそれぞれIFを揃えて実装し切り替え可能にする
- データの流れにDTOを導入
  - DTOは転送目的のクラス。クラス内でデータ変換は行わない。
  - processやstepは、互いのobjectを直接参照せず、DTOを経由することで依存を断ち切る
  - ファイルフォーマットの都合はprocess_componentsに集約、モデリングの都合はDTOに集約
  - DTOのdocstringに、モデルにとって必要な単位を書く
- データの持ち方をテーブルデータではなく、entityクラスベースに変更
  - input_processでは入力ファイルバリデーションがメインで、pandasのまま処理
  - DTOではentityクラスを定義して、entityクラスのリストとして全体データを表現。可読性改善のため。
  - モデルにはDTOを渡す
  - モデルや制約式中のgのイテレーションを止める。g単位でDTOを定義して、g単位で制約を当てる。
    - 火力はblockの単位を発電所から発電機に変える
- input_processでは入力ファイルの厳密な定義とチェックを行う
  - panderaのpa.SchemaModelでschemaを定義
    - 必要カラム（カラム名 = pa.Field(...)）
    - データ範囲（ge=0, le=1）
    - 単位の説明文（description="燃料消費量[t/h]"など）
    - エラーメッセージ（error="容量は0以上の値でなければなりません [単位: MW]"）
  - panderaでschema定義を使って、pd.DataFrameのvalidationを行う
  - panderaでschemaエラーメッセージはpa.SchemaModelのerror=で定義。
- 入力データからドメインロジックで計算した新しい特性値はdomain/featureに入れる
  - common/dtoとは切り離す。ここはあくまで単純な入力。
  - domain/はドメイン情報に依存した実装を集約
- IIT翻訳辞書生成は、既存の実装を諦める
  - リファクタリングできないリスクの方が高い
  - 翻訳にとって最低限のシンプルな構成を考え、柔軟な辞書作成方法を検討する
- 細かいルール（備忘録）
  - constやutilsは多くてもコンポーネントに1つ。色々作って分散させない。
  - Entityの名前は、name_jpとname_enを明示的にする（どっちか分からなくなる）
  - tkoma（tkoma_min_continuous_offなど）を排除。変更前後で値をもつか変換メソッドを用意
  - configの管理クラスを作る（吉田さんに提案したやつ）
- Want（多分やる余裕はない）
  - guribi外部の通し番号を止める。model内では全てIDで管理。

## ディレクトリ構成

```None
job/logic/engine/
├── plan_daily_new/
│   ├── common/                     # 共通レイヤー: システム全体で利用される最低レイヤー
│   │   ├── dto/                    # データ転送オブジェクト: レイヤー間データ交換用
│   │   │   ├── input/              # 入力用DTO: 入力データ構造定義
│   │   │   ├── output/             # 出力用DTO: 出力データ構造定義
│   │   │   ├── intermediate/       # 中間データDTO: ステップ間データ交換用
│   │   │   └── common/             # 共通DTO: 共通で使用するDTO定義
│   │   ├── service/                # 全体で使う共通実装（hint, fix）
│   │   │   ├── hint_service.py     # service毎にクラス作成
│   │   │   ├── optimize_service.py # 抽象的な計算実行を処理。以下2つのIFを揃え、注入して使う。
│   │   │   │   ├── ec2_service.py       # optjobに投げる、結果を受け取る
│   │   │   │   ├── optjob_service.py    # ec2で計算する
│   │   │   └── factory.py          # 1つのFactoryにhandler毎の実装を追加する
│   │   ├── utils/                  # ユーティリティ: 汎用ヘルパー関数、共通処理
│   │   ├── const/                  # システム全体で使う固定値: solファイルパス構造など
│   │   ├── template/               # テンプレートファイル: 出力ファイルtemplateなど
│   │   └── config/                 # configファイルの管理
│   │
│   ├── domain/                     # ドメインレイヤー: modelerに依存しないドメインロジック
│   │   ├── params/                 # modeler共通で使うパラメータ（step名, model名, t_range, 特性値の係数, ...）
│   │   ├── features/               # ドメイン固有情報の特性値計算
│   │   └── services/               # modeler共通ロジック
│   │
│   ├── modelers/                   # モデラーレイヤー: モデラー依存の実装を集約
│   │   ├── pyomo/                  # 最適化コンポーネント: 最適化計算処理
│   │   │   ├── converters/         # コンバーター: 計算結果を出力DTOに変換
│   │   │   ├── modeling/           # step共通の制約式
│   │   │   │   ├── blocks/         # block定義。step間で共通利用される。
│   │   │   │   ├── constraints/    # step共通の制約式
│   │   │   │   │   ├── thermal/    # 火力の制約
│   │   │   │   │   ├── hydro/      # 水力の制約
│   │   │   │   │   └── common/     # 共通の制約
│   │   │   │   ├── models/         # model定義。step間で共通利用される。
│   │   │   │   │   ├── model_a/    
│   │   │   │   │   └── model_b/    
│   │   │   │   └── objectives/     # 目的関数。step間で共通利用される。
│   │   │   ├── service/            # modeler依存service（pyo.optimize, pyo.iis, pyo用のエラーハンドリング, ...）
│   │   │   └── steps/              # modelingのconstraints/block/modelsを利用してstepを構築、実行処理を実装
│   │   │       ├── step1/          
│   │   │       ├── step2/          
│   │   │       └── step3/          
│   │   │
│   │   ├── gurobipy/               
│   │   │
│   │   └── step_factory/           # step1,2,3を別メソッドで生成。modeler_typeを指定。
│   │
│   ├── process_components/         # コンポーネントレイヤー: 個別機能の実装
│   │   ├── input_process/          # 入力コンポーネント
│   │   │   ├── utils.py            # input_process/内の共通化関数
│   │   │   ├── schema/             # pandera.SchemaModelで必要カラム/データ範囲/エラーメッセージ/単位説明を定義
│   │   │   ├── loaders/            # ファイルロード、pd.DataFrameを最低限整形
│   │   │   ├── validators/         # panderaでschemaを使ってpd.DataFrameを検証
│   │   │   ├── converters/         # pd.DataFrameを入力DTOに変換、DTOの期待する値に変換(単位など)
│   │   │   └── processors/         # 入力処理全体の制御
│   │   │
│   │   ├── steps_process/          # 最適化コンポーネント: 抽象stepを生成・実行
│   │   │   ├── utils.py            # steps_process/内の共通化関数
│   │   │   ├── steps/              # 最適化ステップ: 段階的処理の各ステップ
│   │   │   │   ├── step1/          # 抽象step1の実行、出力dtoを得る
│   │   │   │   ├── step2/          # 抽象step2の実行、出力dtoを得る
│   │   │   │   └── step3/          # 抽象step3の実行、出力dtoを得る
│   │   │   └── processors/         # 最適化処理全体の制御
│   │   │
│   │   └── output_process/         # 出力コンポーネント: 結果出力処理
│   │       ├── utils.py            # output_process/内の共通化関数
│   │       ├── schema/             # 出力スキーマ定義
│   │       ├── formatters/         # ファイルの仕様に合わせて出力データを整形
│   │       ├── writers/            # 整形データのファイル書き込み
│   │       └── processors/         # 出力処理全体の制御
│   │
│   ├── pipeline/                   # パイプラインレイヤー: 全体処理フローの制御
│   │   ├── processes/              # プロセス: 主要処理フローの定義
│   │   └── pipeline                # ステップ: パイプラインステップの定義と実行
│   │
│   │
```

## 依存関係

<上位> pipeline → process_conponents → modelers → domain → common <下位>

- 上位レイヤーから下位レイヤ-の方向には依存しても良い。
- 下位レイヤーから上位レイヤー方向の依存は禁止
- process_conponents内の各process間では依存しない。commonのDTO経由で連携する。

## データフロー

### インプットフロー

```None
pipeline/processes_/input_process.py         # 入力処理全体の開始と制御
   ↓
process_components/input/processors/         # 入力処理の実行管理
   ↓
process_components/input/loader/             # ファイルロード、pd.DataFrameを最低限整形
   ↓
process_components/input/validators/         # データの検証
   ↓
process_components/input/converters/         # pd.DataFrameを入力DTOに変換、DTOの期待する値に変換(単位など)
   ↓
common/dto/input/                            # 入力用データオブジェクト
   ↓
domain/features/                             # ドメインパラメータと特性値計算
```

### アウトプットフロー

```None
modelers/pyomo/converters/                   # 計算結果をDTOへ変換
   ↓
common/dto/output/                           # 出力用データオブジェクト
   ↓
pipeline/processes/output_process.py         # 出力処理全体の開始と制御
   ↓
process_components/output/processors/        # 出力処理の実行管理
   ↓
process_components/output/formatters/        # ファイルの仕様に合わせて出力データを整形
   ↓
process_components/output/writers/           # ファイルへの書き出し
```
