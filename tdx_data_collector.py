# The MIT License (MIT)
#
# Copyright (c) 2015-present, Xiaoyou Chen
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

import time
from mootdx.quotes import Quotes


def get_tdx_data():
    """获取通达信实时行情数据"""
    try:
        # 创建Quotes实例
        q = Quotes.factory()
        
        # 要获取的股票列表
        stocks = ['000001', '600219', '601212', '600036', '000858']
        
        # 获取实时行情
        data = q.quotes(symbol=stocks)
        
        # 输出数据
        print(f"\n{'='*80}")
        print(f"获取时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")
        print(f"{'股票代码':<10} {'最新价':<10} {'开盘价':<10} {'最高价':<10} {'最低价':<10} {'成交量':<10}")
        print(f"{'='*80}")
        
        for _, row in data.iterrows():
            code = row['code']
            price = row['price']
            open_price = row['open']
            high = row['high']
            low = row['low']
            volume = row['volume']
            
            print(f"{code:<10} {price:<10.2f} {open_price:<10.2f} {high:<10.2f} {low:<10.2f} {volume:<10,}")
        
        print(f"{'='*80}")
        
        return True
    except Exception as e:
        print(f"获取数据失败: {e}")
        return False


def main():
    """主函数"""
    print("通达信实时数据获取工具")
    print("每5秒获取一次数据")
    print("按 Ctrl+C 退出")
    print("="*80)
    
    try:
        while True:
            get_tdx_data()
            time.sleep(5)  # 5秒获取一次
    except KeyboardInterrupt:
        print("\n退出程序")


if __name__ == "__main__":
    main()
