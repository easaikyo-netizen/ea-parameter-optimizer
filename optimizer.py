import os
import subprocess
import time
import re
from bs4 import BeautifulSoup

# === 設定項目 ===
# パソコン内の MetaTrader 5 インストールフォルダにある terminal64.exe のパスを指定します。
MT5_PATH_CANDIDATES = [
    r"C:\Program Files\MetaTrader 5\terminal64.exe",
    r"C:\Program Files\MetaTrader 5 - XM Trading\terminal64.exe",
]

def find_mt5_executable():
    for path in MT5_PATH_CANDIDATES:
        if os.path.exists(path):
            return path
    return None

def get_mt5_data_path():
    # アクティブなMT5のデータフォルダ（ハッシュ名）を自動で検出します。
    base_path = r"C:\Users\rufee\AppData\Roaming\MetaQuotes\Terminal"
    if not os.path.exists(base_path):
        return None
    dirs = [os.path.join(base_path, d) for d in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, d))]
    if not dirs:
        return None
    # 更新日時が最も新しいものを取得
    dirs.sort(key=os.path.getmtime, reverse=True)
    return dirs[0]

def generate_common_ini(expert_name, symbol, period, from_date, to_date, parameter_name, parameter_value, report_name):
    # MT5をコマンドラインからバックテスト実行させるための設定ファイル（.ini）を作成します。
    ini_content = f"""[Tester]
Expert={expert_name}
Symbol={symbol}
Period={period}
Deposit=10000
Leverage=1:100
Model=1
ExecutionMode=0
Optimization=0
FromDate={from_date}
ToDate={to_date}
ForwardMode=0
Report={report_name}
ReplaceReport=1
ShutdownTerminal=1
Visual=0

[TesterInputs]
{parameter_name}={parameter_value}
"""
    ini_path = os.path.abspath("temp_backtest.ini")
    with open(ini_path, "w", encoding="utf-16le") as f:
        # MT5のINIファイルは UTF-16LE で保存する必要があります
        f.write(ini_content)
    return ini_path

def parse_report_html(report_path):
    # 出力されたHTMLレポートから、純益やプロフィットファクターなどの結果を取得します。
    if not os.path.exists(report_path):
        return None
        
    # UTF-16でデコードして正しく読み込みます
    with open(report_path, "r", encoding="utf-16", errors="ignore") as f:
        html = f.read()
        
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()
    
    total_net_profit = 0.0
    profit_factor = 0.0
    total_trades = 0
    
    # 日本語・英語レポートのレイアウトと表記揺れ、コロンの有無に対応
    profit_match = re.search(r'(?:総損益|純益|純損益|残高差額|Total Net Profit|Total net profit):?\s*([\d .-]+)', text)
    if profit_match:
        try:
            val_str = profit_match.group(1).replace(" ", "").replace(",", "").strip()
            total_net_profit = float(val_str)
        except ValueError:
            pass
            
    # プロフィットファクターの抽出
    pf_match = re.search(r'(?:プロフィットファクター|Profit Factor|Profit factor|PF):?\s*([\d .]+)', text)
    if pf_match:
        try:
            val_str = pf_match.group(1).replace(" ", "").replace(",", "").strip()
            profit_factor = float(val_str)
        except ValueError:
            pass

    # 取引回数の抽出
    trades_match = re.search(r'(?:取引数|総取引数|お取引の総回数|Total Trades|Total trades):?\s*(\d+)', text)
    if trades_match:
        try:
            total_trades = int(trades_match.group(1))
        except ValueError:
            pass
            
    return {
        "profit": total_net_profit,
        "pf": profit_factor,
        "trades": total_trades
    }

def main():
    mt5_path = find_mt5_executable()
    if not mt5_path:
        print("Error: terminal64.exe could not be found.")
        print("Please check your MT5 installation path and edit MT5_PATH_CANDIDATES in optimizer.py.")
        return

    data_path = get_mt5_data_path()
    if not data_path:
        print("Error: MT5 Data folder could not be found.")
        return

    print(f"MT5 Executable found: {mt5_path}")
    print(f"MT5 Data folder found: {data_path}")
    
    # テスト条件の設定
    expert_name = r"Examples\Moving Average\Moving Average.ex5"
    symbol = "EURUSD"
    period = "H1"
    from_date = "2026.01.01"
    to_date = "2026.03.01"
    
    # 最適化するパラメータ名
    param_name = "MaximumRisk"
    param_values = ["0.01", "0.02", "0.05"]
    
    results = []
    
    print(f"\nStarting Parameter Optimization for EA: {expert_name} ({param_name})")
    print("------------------------------------------------------------------")
    
    for val in param_values:
        report_name = f"report_param_{val}"
        report_html_path = os.path.join(data_path, f"{report_name}.htm")
        
        # すでに古いレポートがあれば削除
        if os.path.exists(report_html_path):
            os.remove(report_html_path)
            
        print(f"Running backtest for {param_name} = {val}...")
        
        # INI設定ファイルを生成
        ini_path = generate_common_ini(
            expert_name, symbol, period, from_date, to_date, 
            param_name, val, report_name
        )
        
        # MT5を起動してバックテストを実行
        process = subprocess.Popen([mt5_path, f"/config:{ini_path}"])
        
        # プロセスの終了を待機（最大60秒）
        timeout = 60
        start_time = time.time()
        while process.poll() is None:
            time.sleep(1)
            if time.time() - start_time > timeout:
                process.terminate()
                print("Backtest timed out.")
                break
                
        # レポート解析
        res = parse_report_html(report_html_path)
        if res:
            results.append({
                "value": val,
                "profit": res["profit"],
                "pf": res["pf"],
                "trades": res["trades"]
            })
            print(f"  Result -> Net Profit: {res['profit']:.2f}, PF: {res['pf']:.2f}, Trades: {res['trades']}")
        else:
            print("  Result -> Failed to retrieve report. (Did the backtest run correctly?)")
            
        # 一時ファイルの削除
        if os.path.exists(ini_path):
            os.remove(ini_path)

    # 結果のランキング表示
    print("\n================ Optimization Results ================")
    print(f"Rank | {param_name:<10} | Net Profit | Profit Factor | Trades")
    print("------------------------------------------------------")
    
    sorted_results = sorted(results, key=lambda x: x["profit"], reverse=True)
    for rank, res in enumerate(sorted_results, 1):
        print(f" {rank:<3} | {res['value']:<10} | {res['profit']:>10.2f} | {res['pf']:>13.2f} | {res['trades']:>6}")
    print("======================================================")

if __name__ == "__main__":
    main()
