# EA Parameter Optimizer with Python 🧪

[English] | [日本語](#日本語)

An automated parameter optimization helper tool that runs MT5 backtests programmatically from Python. It allows developers to search for the best Expert Advisor parameters by dynamically generating configurations, running terminal tests in silent mode, and parsing the generated HTML reports to rank the results.

*   **Custom Optimization**: Break free from MT5's default grid optimization. Write custom search logic (e.g., Genetic Algorithms) in Python.
*   **Automated Workflow**: Run backtests, export reports, and parse statistics automatically in a single loop.

---

## How It Works
1. Python generates a dynamic MT5 configuration file (`.ini`) containing test ranges and parameters.
2. Python runs MT5 (`terminal64.exe`) in silent command-line mode to perform the backtest.
3. Once the test finishes, Python parses the exported HTML report using `BeautifulSoup` to extract Net Profit, Profit Factor, and Trade count.
4. Finally, the script outputs a ranked list of the best configurations.

---

## Quick Start

### 1. Installation
Clone the repository and install the dependencies:
```bash
pip install -r requirements.txt
```

### 2. Path Configuration (If needed)
Open `optimizer.py` and modify `MT5_PATH_CANDIDATES` to match your `terminal64.exe` installation path if it is installed in a non-standard directory.

### 3. Usage
Run the script to optimize the built-in "Moving Average.ex5" EA:
```bash
python optimizer.py
```

---

## 日本語

Pythonを使用して、MetaTrader 5 (MT5) のバックテストをプログラムから自動実行し、EAの最適なパラメータを自動探索するツールです。設定ファイル（`.ini`）の動的生成、バックテストのコマンドライン実行、および生成されたHTMLレポートのパースを連続して行い、結果をランキング表示します。

*   **自由な最適化設計**: MT5標準の最適化（グリッドサーチ）の枠を超え、Python側で独自の探索アルゴリズムを自由に組むことができます。
*   **完全自動ワークフロー**: パラメータ変更 ＞ バックテスト実行 ＞ レポート出力 ＞ データ解析を1つのループで完全自動化します。

---

## 使い方

### 1. セットアップ
リポジトリをクローンし、必要なライブラリをインストールします。
```bash
pip install -r requirements.txt
```

### 2. MT5のパス設定（必要な場合）
デフォルトでは主要なMT5のインストール場所を自動検索しますが、異なる場所にインストールしている場合は `optimizer.py` 内の `MT5_PATH_CANDIDATES` を修正し、ご自身の `terminal64.exe` のパスを指定してください。

### 3. 実行方法
以下のコマンドを実行すると、MT5標準の「Moving Average.ex5」EAのパラメータ（MaximumRisk）を変化させたバックテストが自動実行され、最後にランキングが表示されます。
```bash
python optimizer.py
```

## License
MIT License
