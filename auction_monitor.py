import requests
from datetime import datetime
import json
import os
from pathlib import Path

URL = "https://zc-item.taobao.com/auction/993917707265.htm"
DATA_FILE = "data/auction_history.json"

def get_auction_data():
    """获取拍卖数据"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(URL, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        
        import re
        text = response.text
        
        registered = int(re.search(r'(\d+)\s*人报名', text).group(1))
        reminders = int(re.search(r'(\d+)\s*人设置提醒', text).group(1))
        views = int(re.search(r'(\d+)\s*次围观', text).group(1))
        
        return {
            'registered': registered,
            'reminders': reminders,
            'views': views,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    except Exception as e:
        print(f"❌ 获取数据失败: {str(e)}")
        return None

def save_data(data):
    """保存数据到JSON"""
    Path("data").mkdir(exist_ok=True)
    
    history = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            history = json.load(f)
    
    history.append(data)
    
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 数据已保存: 报名 {data['registered']}, 提醒 {data['reminders']}, 围观 {data['views']}")

def generate_report(data, history):
    """生成报告"""
    report = f"\n{'='*50}\n"
    report += f"📊 拍卖数据监控报告 - {data['timestamp']}\n"
    report += f"{'='*50}\n\n"
    report += f"📈 当前数据:\n"
    report += f"  👥 报名人数: {data['registered']}\n"
    report += f"  🔔 提醒人数: {data['reminders']}\n"
    report += f"  👀 围观次数: {data['views']}\n\n"
    
    if len(history) >= 2:
        prev = history[-2]
        report += f"📊 较上次变化:\n"
        report += f"  报名: {data['registered'] - prev['registered']:+d}\n"
        report += f"  提醒: {data['reminders'] - prev['reminders']:+d}\n"
        report += f"  围观: {data['views'] - prev['views']:+d}\n\n"
    
    if len(history) >= 7:
        week_start = history[-7]
        report += f"📅 过去7天统计:\n"
        report += f"  报名增长: {data['registered'] - week_start['registered']:+d}\n"
        report += f"  提醒增长: {data['reminders'] - week_start['reminders']:+d}\n"
        report += f"  围观增长: {data['views'] - week_start['views']:+d}\n"
    
    report += f"{'='*50}\n"
    return report

def main():
    """主函数"""
    print("🚀 开始执行拍卖数据监控任务...")
    
    data = get_auction_data()
    
    if data:
        history = []
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                history = json.load(f)
        
        save_data(data)
        history.append(data)
        
        report = generate_report(data, history)
        print(report)
        
        if os.getenv('GITHUB_OUTPUT'):
            with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
                f.write(f"registered={data['registered']}\n")
                f.write(f"reminders={data['reminders']}\n")
                f.write(f"views={data['views']}\n")
    else:
        print("❌ 数据获取失败")
        exit(1)

if __name__ == "__main__":
    main()
