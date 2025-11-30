import requests
from datetime import datetime
import json
import os
from pathlib import Path
import re
from bs4 import BeautifulSoup

URL = "https://zc-item.taobao.com/auction/993917707265.htm"
DATA_FILE = "data/auction_history.json"

def get_auction_data():
    """获取拍卖数据"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        print("📡 正在访问淘宝拍卖页面...")
        response = requests.get(URL, headers=headers, timeout=30)
        response.encoding = 'utf-8'
        
        if response.status_code != 200:
            print(f"❌ HTTP请求失败，状态码: {response.status_code}")
            return None
        
        text = response.text
        print(f"✅ 成功获取页面内容，长度: {len(text)} 字符")
        
        # 尝试使用正则表达式提取数据
        registered_match = re.search(r'(\d+)\s*人报名', text)
        reminders_match = re.search(r'(\d+)\s*人设置提醒', text)
        views_match = re.search(r'(\d+)\s*次围观', text)
        
        # 检查是否所有数据都成功提取
        if not registered_match:
            print("❌ 无法提取'报名人数'数据")
            # 尝试查找页面中是否包含关键词
            if '人报名' in text:
                print("⚠️  页面中包含'人报名'关键词，但格式可能不匹配")
            else:
                print("⚠️  页面中未找到'人报名'关键词，可能被反爬虫拦截")
            return None
            
        if not reminders_match:
            print("❌ 无法提取'提醒人数'数据")
            return None
            
        if not views_match:
            print("❌ 无法提取'围观次数'数据")
            return None
        
        registered = int(registered_match.group(1))
        reminders = int(reminders_match.group(1))
        views = int(views_match.group(1))
        
        print(f"✅ 数据提取成功: 报名{registered}, 提醒{reminders}, 围观{views}")
        
        return {
            'registered': registered,
            'reminders': reminders,
            'views': views,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
    except requests.exceptions.Timeout:
        print("❌ 请求超时: 连接淘宝服务器超过30秒")
        return None
    except requests.exceptions.ConnectionError:
        print("❌ 连接错误: 无法连接到淘宝服务器")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求失败: {str(e)}")
        return None
    except ValueError as e:
        print(f"❌ 数据转换失败: {str(e)}")
        return None
    except Exception as e:
        print(f"❌ 获取数据失败: {type(e).__name__}: {str(e)}")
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
    report += f"   👥 报名人数: {data['registered']}\n"
    report += f"   🔔 提醒人数: {data['reminders']}\n"
    report += f"   👀 围观次数: {data['views']}\n\n"
    
    if len(history) >= 2:
        prev = history[-2]
        report += f"📊 较上次变化:\n"
        report += f"   报名: {data['registered'] - prev['registered']:+d}\n"
        report += f"   提醒: {data['reminders'] - prev['reminders']:+d}\n"
        report += f"   围观: {data['views'] - prev['views']:+d}\n\n"
    
    if len(history) >= 7:
        week_start = history[-7]
        report += f"📅 过去7天统计:\n"
        report += f"   报名增长: {data['registered'] - week_start['registered']:+d}\n"
        report += f"   提醒增长: {data['reminders'] - week_start['reminders']:+d}\n"
        report += f"   围观增长: {data['views'] - week_start['views']:+d}\n"
    
    report += f"{'='*50}\n"
    return report

def main():
    """主函数"""
    print("🚀 开始执行拍卖数据监控任务...")
    print(f"⏰ 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 目标URL: {URL}\n")
    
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
        print("\n❌ 数据获取失败！")
        print("\n可能的原因:")
        print("1. 淘宝反爬虫机制阻止了访问")
        print("2. 网络连接问题")
        print("3. 页面结构发生了变化")
        print("\n建议解决方案:")
        print("1. 稍后重试")
        print("2. 使用浏览器手动检查页面是否正常")
        print("3. 考虑使用Selenium等工具模拟浏览器访问")
        exit(1)

if __name__ == "__main__":
    main()
