---
description: 
globs: 
alwaysApply: true
---
# GRID Pythonコーディングルール

以下のコーディングを遵守すること。


## コーディングスタイル

- ruff.tomlの設定のruffの警告なきこと
- デフォルト設定のblack formatterに従うこと
- isortコマンドをデフォルトの設定で実行し、import文を適切な順序で並べる。
- 全ての関数・メソッドの引数・返り値・クラス属性に対して型ヒントを導入する。
- プロジェクト内での文字列に対するダブルクォーテーション・シングルクォーテーションは統一する。
  - ただし、ダブルクォーテーション・シングルクォーテーションを含む文字列は除く。
- インデントは半角スペース4つで統一する。


## 命名規則

以下の項目を遵守する。

- モジュール名: lower_with_under
- クラス名: CapWords
- 関数/メソッド名: lower_with_under()
- ローカル変数: lower_with_under
- 定数: CAPS_WITH_UNDER
- メソッドの第1変数名はself
- クラスメソッドの第1変数名はcls
- クラスのprivate属性はアンダースコア1つで始める。
- クラスのpublic属性はアンダースコアで始めない。


## 禁止事項

以下の使用は禁止

- import * などのスターimport
- グローバル変数
- 1文字変数
  - 原則禁止、以下の場合のみ許可。
    - カウンター、イテレータ（i, j, k, vなど）
    - try/except句のe
    - with句のf
- 予約語(キーワード)・組み込み関数と同じ変数名
- 例外処理における、生のExcept, BaseExceptionの利用
- 不自然な位置での改行
- print文。代わりにloggerを使う。
- プロダクションコードのassert文。テストコードのみ許可する。
- クラスオブジェクトのprivate属性に外からアクセス


## 制限事項

以下の項目は可能な限り避ける。  


- 日本語をローマ字読みにしたもの。
  - 固有名詞や、ドメイン特有の用語で英語にすることが困難なもの等は除く。


## 推奨事項

本章に記載の内容は可能な限り遵守する。

### モジュール（関数/クラス/ファイル）を小さく作る

大きなモジュールは可読性を著しく下げる原因となる。  
以下の観点で小さな実装に分割することを検討する。

#### 役割を最小限にする

- 1つの関数/クラス/ファイルに複数の役割を持たせない。
- 関数名/クラス名/ファイル名と関係の無い機能や情報を持たせない。
- 上記に該当する場合は実装の分割を検討する。

#### 行数上限の目安 （コメント行除く）

- 関数: 40行（google style）
  - 後述するコードメトリクス解析ツールの使用を推奨
- クラス: 300行（Gridルール）
- ファイル: 500行（Gridルール）

---

### コードメトリクスの静的解析ツールでwarningが出ないようにする

行数、文字数、循環複雑度など、コード品質を評価する指標（コードメトリクス）がいくつか存在する。  
基準値以下のコードメトリクスを維持することで、コード全体の品質をある程度担保できる。  
コードメトリクスを自動チェックする静的解析ツールとしてはlizardを推奨する。  
以下を参考に、コードメトリクスのチェックと逸脱箇所の修正を定期的に実施する。

コードメトリクスのチェック手順:

- lizardにより静的解析を実行
- warning発生箇所を修正

コードメトリクスの逸脱基準値の参考値:

- 関数の長さ: 40行
- 循環的複雑度: 10

lizardの詳細な使用方法については[document.md](mdc:document.md)を参照。

---

### 適切にフォルダ分けする

小さな（役割が小さく行数が少ない）実装へ分割を進めると、ファイル数が増加する。  
そのため、どこに何があるかを分かり易くするためには、適切なフォルダ分けが必要となる。  
以下の観点を参考に、フォルダ構成を検討する。

- フォルダの役割がわかるフォルダ名をつける。
- 他のフォルダと役割を重複させない。
- 他のフォルダとのレベル感を揃える。

---

### 適切な名前をつける

あまりにも長い変数名や関数名は可読性を下げる。  
ただし、短すぎる名前も同じように可読性を下げる。  
特に実装中は様々な情報が頭に入っているため、詳細な事前知識がないと分からない変数名や関数名をつけてしまいがち。  
詳細な事前知識を忘れてしまった数ヶ月後の自分や、そもそも事前知識のない第三者が見ても、内容が想像できる適切な名前をつけることは、可読性改善のために非常に重要。
以下を参考に適切な名前を検討すること。

#### 大方針

- 第三者が見ても名前から目的や意味が想像できる。
- 名前と用途や処理と合っている。
- 名前に書かれている以外の処理や役目を持たない。

#### アンチパターン

名前と用途や処理が一致しない。

  ```python
  # NG: calculateという名前で、計算+後処理+ファイル保存を全て行う
  calculate_xxx()
  
  # OK: 計算、後処理、ファイル保存を別関数に分割
  calculate_xxx()
  convert_xxx_result()
  save_xxx()
  ```

第三者が分からない数字やIDをつける。

  ```python
  # NG
  result_1, result_2, result_3
  
  # OK: 数字の代わりに内容を説明する文字列をつける
  xxx_result, yyy_result, zzz_result
  ```

単語を省略し過ぎる。

  ```python
  # NG
  gen_pred_ms()
  
  # OK
  generate_prediction_models()
  ```

広すぎる名前。

  ```python
  # NG: 抽象的
  info
  
  # OK: 内容を説明する文字列をつけて具体化する
  xxx_info
  ```

#### booleanの名前

  ```python
  # NG: 何の判断結果かが曖昧
  xxx_flag, check_xxx
  
  # OK: 何の判断判断かが明確
  is_xxx, has_xxx, can_xxx, exists_xxx, should_xxx
  ```

### 関数呼び出し時の引数キー指定

関数呼び出し時に、関数引数のキー名を指定することで、データの受け渡しが分かりやすくなることがある。  
以下に示す例を参考に、キー名の指定を検討する。

#### キー指定不要なケース

- キー名と変数名が同じ（またはほぼ同じ）

  ```python
  def get_xxx(input_data, start_date):
      ...
      return xxx
  
  xxx = get_xxx(input_data, obj.start_date())
  ```

#### キー指定推奨ケース

- キー名と変数名が異なる。

  ```python
  def get_xxx(input_data, start_date):
      ...
      return xxx
  
  xxx = get_xxx(input_data=None, start_date=today)
  ```

- オプション引数にリテラルを代入。

  ```python
  def get_xxx(input_data, start_date, target_column=None):
      ...
      return xxx
  
  xxx = get_xxx(input_data, start.date(), target_column='price')
  ```

- 引数が多い。

  ```python
  def get_xxx(aaa, bbb, ccc, ddd, eee, fff, ggg):
      ...
      return xxx
  
  xxx = get_xxx(aaa=obj.aaa, 
                bbb=obj.bbb, 
                ccc=obj.ccc, 
                ddd=obj.ddd, 
                eee=obj.eee, 
                fff=obj.fff, 
                ggg=obj.ggg)
  ```

---

### docstringを書く

- クラスメソッド・関数
  - 可能な限り英語で記述する。
  - 関数のdocstringには、関数を呼び出す側が中身を読むことなくコードを書くのに必要十分な情報を記載する。  
  - 実装の詳細についてはdocstringではなく、関数内のコメントで説明する。
  - 以下の全ての条件を満たす場合を除き、docstringを付ける。
    - プライベートメソッドである。
    - 非常に短い。
    - 何をしているのか明らか。
  - docstringのフォーマットは、以下に示す[Google Style](mdc:https:/google.github.io/styleguide/pyguide.html#s3.8-comments-and-docstrings)に準拠する。
    - Summary lineは必ず記述する。
    - Argsは変数名・関数名・型ヒントから明らかな場合は省略可能。
    - エラーをRaiseする場合、Raisesは必ず記述する。
    - 同じファイル内では可能な範囲で同じdocstringスタイルを使うことを推奨する。

  ```python
  def google_sample(param1: int, param2: str) -> bool:
      """関数の概要
  
      詳細な関数の説明 
  
      Args:
          param1 : param1の説明
          param2 : param2の説明
  
      Returns:
          returnする変数の説明 
  
      Raises:
          ValueError: param1は0以外。 
  
      """
      return True
  ```


- クラスにもdocstringを書く。Publicなattributeには関数のArgs(parameters)と同様のフォーマットで説明を載せる。

  ```python
  class GoogleSampleClass:
      """クラスの概要
  
      詳細なクラスの説明 
  
      Attributes:
          likes_spam: spamが好きかどうかを表すbool変数 
          eggs: 産んだ卵の数を表すint型変数 
      """
  
      def __init__(self, likes_spam: bool = False):
          """サンプルクラスの初期化"""
          self.likes_spam = likes_spam
          self.eggs = 0
  ```

### コメント

- 完全な文章で記述すること。
- 可能な限り英語で記述する。
- 処理内容をなぞるのではなく、**何故その処理をしているか**など、コードに現れない情報を残すことを心がける。

#### アノテーションコメント

コメントに特定のメタ情報を付加する場合は，下記の通りアノテーションコメントとして記述する。  
記述する場所は、通常のコメントでもdocstring内でも構わない。
  
| アノテーション | 用途                                       |
| :------------- | :-------------------------------------- |
| `# FIXME:`     | 既知の不具合があり，修正を要する場合          |
| `# HACK:`      | 適切でない実装がなされている箇所がある場合     |
| `# NOTE:`      | コードから読み取れない付加情報を記述する場合   |
| `# OPTIMIZE:`  | 非効率な実装のため最適化すべき箇所がある場合   |
| `# TODO:`      | 後ほど追加や修正をすべき箇所がある場合        |
| `# WARNING:`   | 注意を要する箇所がある場合                  |
| `# XXX:`       | なぜ動作するのか不明など，危険な箇所がある場合 |
