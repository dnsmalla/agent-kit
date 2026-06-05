---
description: 
globs: 
alwaysApply: true
---
コード生成において、クラスを実装する際は以下の設計5ルールを遵守すること。


**設計5ルール：**

| ルール | 内容 |
|--------|------|
| **ルール1** | **全ての実装クラスは、インターフェイスを実装する** |
| **ルール2** | **オブジェクトは常にインターフェイスであると仮定する** |
| **ルール3** | **インターフェイスは契約を定義する** |
| **ルール4** | **インスタンスの生成はファクトリーメソッドを通じて行う** |
| **ルール5** | **実装にはテストを伴う** |

設計5ルールは、SOLIDの原則を始めとする様々なモジュール設計の知見を調査し、  
その中から最適化プロジェクトに特に必要なものをルール化したものである。  
つまり、これらのルールの実践により、変更しやすく、理解しやすく、再利用しやすいモジュール設計を、効率よく実現できると言える。

以下に、5つのルール毎の詳細を説明する。

---

### ルール1: 全ての実装クラスは、インターフェイスを実装する

具体的な処理を行うクラス(=実装クラス)は、インターフェイスを実装する。  
ここで、インターフェイスとは、メソッドの定義だけが行われたクラスを指す。  
"実装クラスがインターフェイスを実装"とは、実装クラスにおいて、インターフェイスに定義された全てのメソッドを実装することを意味する。  
インターフェイスには、全てのpublicメソッドが定義されていること。  
privateメソッドは、実装クラス特有のものが存在しても良い。

```python
from abc import ABC, abstractmethod


# インターフェイス
class IShape(ABC): # ABCを継承したクラスはインスタンス化出来ない。
    @abstractmethod
    def calculateArea(self) -> float:
        # インターフェイスなので、何もしない。
        # ABCを継承して@abstractmethodを付けておくと、このメソッドは実装クラスで必ず実装が必要になる。
        # また、型ヒントで定義している値を返さなくてもmypyエラーは出ない。
        pass

# 実装クラス
class Rectangle(IShape): # <--- IShapeを継承する。 
    def __init__(self, width: float, height: float) -> None:
        self._width: float = width
        self._height: float = height

    # インターフェイスで定義されているメソッドは必ず実装する。
    def calculateArea(self) -> float:
        return self._width * self._height
```

以下の用途のクラスは、例外的にインターフェイスを継承しなくても良いものとする。  

- データクラス
- ファクトリークラス([ルール4](mdc:#ルール4-インスタンスの生成はファクトリーメソッドを通じて行う))参照

### ルール2: オブジェクトは常にインターフェイスであると仮定する

メソッドの引数、戻り値にオブジェクトが存在する場合、実装クラスではなくインターフェイスクラスであると想定する。  
Pythonでは、型ヒントにインターフェイスクラスを指定する。  

OK:

```python
    def printArea(shape: IShape): # インターフェイスを型ヒントに指定
        print(shape.calculateArea())
```

NG:

```python
    def printArea(shape: Rectangle): # 実装クラスを型ヒントに指定してはいけない
        print(shape.calculateArea())
```

#### 補足: クラス外からのインターフェイスで定義されていないアトリビュートへのアクセスについて

ルール1,2を守ると、外部からは原則インターフェイスで定義されたアトリビュートのみにしかアクセスできない。  
つまり、原則パブリックメソッド以外にはドットアクセスは出来なくなる。

NG

```python
class Rectangle(IShape): #
    def __init__(self, width: float, height: float) -> None:
        # width, heightはインターフェイスに定義されていないので、publicとして定義してはいけない。 
        self._width: float = width 
        self._height: float = height

rectangle = Rectangle(width=5, height=6)
print(rectangle.width)
```

Rectangleのwidthを外からアクセスしたい場合は、以下のようにアクセスするためのメソッドを用意する。

OK:

```Python
class IShape(ABC):
    @abstractmethod
    def calc_area(self) -> float:
        pass

    @abstractmethod
    def get_width(self) -> float:
        pass

class Rectangle(IRectangle):
    .
    .
    def get_width(self):
        return self._width
```

もしも上記Rectangleクラスとは違う実装クラス(例えばCircleクラス)で、
別のAttributeにアクセスする必要がある場合は、インターフェイスも分ける必要がある。

```Python
class IShape(ABC):
    @abstractmethod
    def calc_area(self) -> float:
        pass

class IRectangle(IShape, ABC):
    @abstractmethod
    def get_width(self) -> float:
        pass

class ICircle(IShape, ABC):
    @abstractmethod
    def get_radius(self) -> float:
        pass

class Rectangle(IRectangle):
    .
    .
    .
    def get_width(self) -> float:
        return self._width


class Circle(ICircle):
    .
    .
    .
    def get_radius(self) -> float:
        return self._radius
```

### ルール3: インターフェイスは契約を定義する

契約とは具体的には以下の内容を指す。  
また、それぞれの内容をPythonコード内で表現する方法を括弧内に記述した。

- 事前条件
  - 引数の型 (型ヒント)
  - 引数が満たすべき条件 (満たしていない時にraiseするエラーをdocstringに書く)
  - インスタンスが満たすべき条件 (満たしていない時にraiseするエラーをdocstringに書く)
- 事後条件
  - 戻り値の型 (型ヒント)
  - 終わった時のインスタンスの状態 (テスト)
  - 戻り値が満たすべき条件 (テスト)

以下のPythonコード例ではテスト以外の項目を示す。
テストに関してはルール5を参照すること。

```python
class IShape(ABC):
    @abstractmethod
    def calculateArea(self) -> float:
        """
        Returns
        -------
        float
            Area of the shape.
        """
        pass

class Rectangle(IShape):
    def __init__(self, width: float, height: float) -> None:
        self._width: float = width
        self._height: float = height

    # 実装クラスの戻り値、戻り値、raiseはインターフェイスクラスと同じにする.
    def calculateArea(self) -> float:
        """
        Returns
        -------
        float
            The area of the rectangle.

        """
        return self._width * self._height
```

NG:

```python
class Rectangle(IShape): 
    def calculateArea(self) -> list: # IShapeと違う戻り値を指定する
        return [self._width * self._height]
```

### ルール4: インスタンスの生成はファクトリーメソッドを通じて行う

インスタンスはクラスから直接インスタンス化せず、インスタンス化するためのメソッド(ファクトリーメソッド)を指定する。  
ファクトリーメソッドは、ファクトリークラスから作っても良いし、該当するクラスのクラスメソッドから作っても良い。  
また、ルール1で述べたように、ファクトリークラスは例外的にインターフェイスクラスを継承しなくても良い。  

ルール3に記述されている通り、ファクトリーメソッドの戻り値はインターフェイスを仮定すること。  

OK:

```python
# ファクトリークラスから作る場合
class ShapeFactory:
    @staticmethod
    def createRectangle(width: float, height: float) -> IShape: # ルール3にある通り、戻り値もインターフェイスにすること。
        return Rectangle(width, height)

# 自分のクラスのクラスメソッドとして作る場合
class Rectangle(IShape):
    .
    .
    .
    @classmethod
    def createRectangle(cls, width: float, height: float) -> IShape:
        return cls(width, height)

    @classmethod
    def createRectangleFromDict(cls, parameters: dict) -> IShape:
        return cls(width=parameters['width'], height=parameters['height'])
    
# インスタンス生成はファクトリーメソッドから行う。
rectangle = ShapeFactory.createRectangle(width, height)
rectangle = Rectangle.createRectangle(width, height)
rectangle = Rectangle.createRectangleFromDict({'width': width, 'height': height})
```

NG:

```python
# 直接Rectangleクラスからインスタンス化しない
rectangle = Rectangle(width, height)

# こういったparamsを受け取るようなファクトリーメソッドを定義する。
rectangle = Rectangle(params['width'], params['height'])
```

### ルール5: 実装にはテストを伴う

原則、実装に対してはテストコードを伴うこと。
ルール2で述べた契約の内、戻り値やインスタンスの状態が満たすべき条件はテストを使って表現する。

```python
def test_rectangle_area() -> None:
    rect: IShape = ShapeFactory.createRectangle(width=5, height=4)
    assert rect.calculateArea() == 20
```

ディレクトリ構造は、testディレクトリ以下にapplicationと同じディレクトリ構造を作ることを推奨する。  


