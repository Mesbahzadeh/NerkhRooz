from django.shortcuts import render
import requests
import json
from datetime import datetime
import os

# کلید API - در PythonAnywhere از Environment Variables استفاده کنید
API_KEY = os.environ.get('CURRENCY_API_KEY', 'FreeheGepIWzyj5iptdqvbEkyzAsBiT5')
GOLD_CURRENCY_API = 'https://BrsApi.ir/Api/Market/Gold_Currency.php'

def to_persian_num(value):
    """تبدیل اعداد انگلیسی به فارسی"""
    if value is None:
        return ''
    
    str_value = str(value)
    persian_digits = {
        '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
        '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'
    }
    
    result = str_value
    for eng, per in persian_digits.items():
        result = result.replace(eng, per)
    
    return result

def format_price(value):
    """قالب‌بندی قیمت با جداکننده هزارگان فارسی"""
    if value is None:
        return ''
    
    try:
        num = float(value)
        
        if abs(num) < 1000:
            formatted = f"{num:,.2f}"
        else:
            formatted = f"{num:,.0f}"
        
        formatted = formatted.replace(',', '٬')
        
        if '.' in formatted:
            parts = formatted.split('.')
            formatted = parts[0] + '٫' + parts[1]
        
        persian_digits = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
        formatted = formatted.translate(persian_digits)
        
        return formatted
    except (ValueError, TypeError):
        return str(value)

def get_time():
    return datetime.now().strftime('%H:%M')

def fetch_all_market_data():
    try:
        print("Fetching market data from API...")
        response = requests.get(f'{GOLD_CURRENCY_API}?key={API_KEY}', timeout=10)
        api_data = response.json()
        
        currencies = []
        gold = []
        crypto = []
        
        # پردازش ارزها
        if 'currency' in api_data and isinstance(api_data['currency'], list):
            for item in api_data['currency']:
                symbol = item.get('symbol', '')
                name = item.get('name', symbol)
                price = item.get('price', 0)
                change = item.get('change_percent', 0)
                
                icon_map = {
                    'USD': '💵', 'EUR': '💶', 'GBP': '💷', 'AED': '🇦🇪',
                    'TRY': '🇹🇷', 'JPY': '🇯🇵', 'KWD': '🇰🇼', 'AUD': '🇦🇺',
                    'CAD': '🇨🇦', 'CNY': '🇨🇳', 'SAR': '🇸🇦', 'CHF': '🇨🇭',
                    'INR': '🇮🇳', 'PKR': '🇵🇰', 'IQD': '🇮🇶', 'RUB': '🇷🇺',
                    'AZN': '🇦🇿', 'GEL': '🇬🇪'
                }
                
                icon = icon_map.get(symbol, '💵')
                
                # USDT_IRT را به کریپتو اضافه می‌کنیم
                if symbol == 'USDT_IRT':
                    crypto.append({
                        'id': 'usdt_irt',
                        'title': 'تتر (تومان)',
                        'symbol': 'USDT',
                        'price': float(price) if price else 0,
                        'formatted_price': format_price(price),
                        'changePercent': float(change) if change else 0,
                        'formatted_change': to_persian_num(f"{float(change):.2f}" if change else "0.00"),
                        'type': 'CRYPTO',
                        'updatedAt': item.get('time', get_time()),
                        'icon': 'https://assets.coingecko.com/coins/images/325/large/tether.png'
                    })
                else:
                    currencies.append({
                        'id': symbol.lower(),
                        'title': name,
                        'symbol': symbol,
                        'price': float(price) if price else 0,
                        'formatted_price': format_price(price),
                        'changePercent': float(change) if change else 0,
                        'formatted_change': to_persian_num(f"{float(change):.2f}" if change else "0.00"),
                        'type': 'FIAT',
                        'updatedAt': item.get('time', get_time()),
                        'icon': icon
                    })
        
        # پردازش طلا
        if 'gold' in api_data and isinstance(api_data['gold'], list):
            for item in api_data['gold']:
                symbol = item.get('symbol', '')
                name = item.get('name', symbol)
                price = item.get('price', 0)
                change = item.get('change_percent', 0)
                
                if 'COIN' in symbol:
                    if 'QUARTER' in symbol: icon = '¼🪙'
                    elif 'HALF' in symbol: icon = '½🪙'
                    elif '1G' in symbol: icon = '🪙'
                    else: icon = '🪙'
                elif 'GOLD' in symbol:
                    icon = '🥇'
                else:
                    icon = '🪙'
                
                gold.append({
                    'id': symbol.lower(),
                    'title': name,
                    'symbol': symbol,
                    'price': float(price) if price else 0,
                    'formatted_price': format_price(price),
                    'changePercent': float(change) if change else 0,
                    'formatted_change': to_persian_num(f"{float(change):.2f}" if change else "0.00"),
                    'type': 'GOLD',
                    'updatedAt': item.get('time', get_time()),
                    'icon': icon
                })
        
        # پردازش ارزهای دیجیتال
        if 'cryptocurrency' in api_data and isinstance(api_data['cryptocurrency'], list):
            crypto_icons = {
                'BTC': 'https://assets.coingecko.com/coins/images/1/large/bitcoin.png',
                'ETH': 'https://assets.coingecko.com/coins/images/279/large/ethereum.png',
                'USDT': 'https://assets.coingecko.com/coins/images/325/large/tether.png',
                'XRP': 'https://assets.coingecko.com/coins/images/44/large/xrp.png',
                'BNB': 'https://assets.coingecko.com/coins/images/825/large/bnb.png',
                'SOL': 'https://assets.coingecko.com/coins/images/4128/large/solana.png',
                'USDC': 'https://assets.coingecko.com/coins/images/6319/large/usdc.png',
                'TRX': 'https://assets.coingecko.com/coins/images/1094/large/tron.png',
                'DOGE': 'https://assets.coingecko.com/coins/images/5/large/dogecoin.png',
                'ADA': 'https://assets.coingecko.com/coins/images/975/large/cardano.png',
                'LINK': 'https://assets.coingecko.com/coins/images/877/large/chainlink-new-logo.png',
                'XLM': 'https://assets.coingecko.com/coins/images/100/large/stellar.png',
                'AVAX': 'https://assets.coingecko.com/coins/images/12559/large/avax.png',
                'SHIB': 'https://assets.coingecko.com/coins/images/11939/large/shiba.png',
                'LTC': 'https://assets.coingecko.com/coins/images/2/large/litecoin.png',
                'DOT': 'https://assets.coingecko.com/coins/images/12171/large/polkadot.png',
                'UNI': 'https://assets.coingecko.com/coins/images/12504/large/uniswap.png',
                'ATOM': 'https://assets.coingecko.com/coins/images/1481/large/cosmos_hub.png',
                'FIL': 'https://assets.coingecko.com/coins/images/12817/large/filecoin.png'
            }
            
            for item in api_data['cryptocurrency']:
                symbol = item.get('symbol', '')
                name = item.get('name', symbol)
                price = item.get('price', 0)
                change = item.get('change_percent', 0)
                
                icon = crypto_icons.get(symbol, 'https://assets.coingecko.com/coins/images/1/large/bitcoin.png')
                
                crypto.append({
                    'id': symbol.lower(),
                    'title': name,
                    'symbol': symbol,
                    'price': float(price) if price else 0,
                    'formatted_price': format_price(price),
                    'changePercent': float(change) if change else 0,
                    'formatted_change': to_persian_num(f"{float(change):.2f}" if change else "0.00"),
                    'type': 'CRYPTO',
                    'updatedAt': item.get('time', get_time()),
                    'icon': icon
                })
        
        return {
            'currencies': currencies[:15],  # فقط 15 آیتم اول
            'gold': gold[:10],              # فقط 10 آیتم اول
            'crypto': crypto[:15],          # فقط 15 آیتم اول
        }
        
    except Exception as e:
        print(f"Error fetching data: {e}")
        # داده‌های نمونه
        return get_fallback_data()

def get_fallback_data():
    """داده‌های نمونه"""
    return {
        'currencies': [
            {'id': 'usd', 'title': 'دلار آمریکا', 'symbol': 'USD', 'price': 130360, 'formatted_price': format_price(130360), 'changePercent': 0.52, 'formatted_change': '۰٫۵۲', 'type': 'FIAT', 'updatedAt': get_time(), 'icon': '💵'},
            {'id': 'eur', 'title': 'یورو اروپا', 'symbol': 'EUR', 'price': 153380, 'formatted_price': format_price(153380), 'changePercent': 0.72, 'formatted_change': '۰٫۷۲', 'type': 'FIAT', 'updatedAt': get_time(), 'icon': '💶'},
            {'id': 'gbp', 'title': 'پوند انگلیس', 'symbol': 'GBP', 'price': 174600, 'formatted_price': format_price(174600), 'changePercent': 0.7, 'formatted_change': '۰٫۷۰', 'type': 'FIAT', 'updatedAt': get_time(), 'icon': '💷'},
            {'id': 'aed', 'title': 'درهم امارات', 'symbol': 'AED', 'price': 35507, 'formatted_price': format_price(35507), 'changePercent': 0.54, 'formatted_change': '۰٫۵۴', 'type': 'FIAT', 'updatedAt': get_time(), 'icon': '🇦🇪'},
            {'id': 'try', 'title': 'لیر ترکیه', 'symbol': 'TRY', 'price': 3050, 'formatted_price': format_price(3050), 'changePercent': 0.33, 'formatted_change': '۰٫۳۳', 'type': 'FIAT', 'updatedAt': get_time(), 'icon': '🇹🇷'}
        ],
        'gold': [
            {'id': 'ir_coin_emami', 'title': 'سکه امامی', 'symbol': 'Coin', 'price': 141795000, 'formatted_price': format_price(141795000), 'changePercent': 0.56, 'formatted_change': '۰٫۵۶', 'type': 'GOLD', 'updatedAt': get_time(), 'icon': '🪙'},
            {'id': 'ir_coin_bahar', 'title': 'سکه بهار آزادی', 'symbol': 'Coin', 'price': 136570000, 'formatted_price': format_price(136570000), 'changePercent': 1.93, 'formatted_change': '۱٫۹۳', 'type': 'GOLD', 'updatedAt': get_time(), 'icon': '🪙'},
            {'id': 'ir_coin_half', 'title': 'نیم سکه', 'symbol': 'Half', 'price': 76820000, 'formatted_price': format_price(76820000), 'changePercent': 1.29, 'formatted_change': '۱٫۲۹', 'type': 'GOLD', 'updatedAt': get_time(), 'icon': '½🪙'},
            {'id': 'ir_coin_quarter', 'title': 'ربع سکه', 'symbol': 'Quarter', 'price': 43770000, 'formatted_price': format_price(43770000), 'changePercent': 0.37, 'formatted_change': '۰٫۳۷', 'type': 'GOLD', 'updatedAt': get_time(), 'icon': '¼🪙'},
            {'id': 'ir_gold_18k', 'title': 'طلای ۱۸ عیار', 'symbol': 'Gold', 'price': 13600100, 'formatted_price': format_price(13600100), 'changePercent': 0.55, 'formatted_change': '۰٫۵۵', 'type': 'GOLD', 'updatedAt': get_time(), 'icon': '🥇'}
        ],
        'crypto': [
            {'id': 'btc', 'title': 'بیت‌کوین', 'symbol': 'BTC', 'price': 86403.05, 'formatted_price': format_price(86403.05), 'changePercent': -3.48, 'formatted_change': '۳٫۴۸-', 'type': 'CRYPTO', 'updatedAt': get_time(), 'icon': 'https://assets.coingecko.com/coins/images/1/large/bitcoin.png'},
            {'id': 'eth', 'title': 'اتریوم', 'symbol': 'ETH', 'price': 2945.36, 'formatted_price': format_price(2945.36), 'changePercent': -5.69, 'formatted_change': '۵٫۶۹-', 'type': 'CRYPTO', 'updatedAt': get_time(), 'icon': 'https://assets.coingecko.com/coins/images/279/large/ethereum.png'},
            {'id': 'usdt', 'title': 'تتر', 'symbol': 'USDT', 'price': 0.9998, 'formatted_price': format_price(0.9998), 'changePercent': -0.02, 'formatted_change': '۰٫۰۲-', 'type': 'CRYPTO', 'updatedAt': get_time(), 'icon': 'https://assets.coingecko.com/coins/images/325/large/tether.png'}
        ]
    }

def index(request):
    """صفحه اصلی"""
    data = fetch_all_market_data()
    
    context = {
        'currencies': data['currencies'],
        'gold': data['gold'],
        'crypto': data['crypto'],
        'loading': False,
        'analysis': "نرخ روز - مرجع قیمت‌های لحظه‌ای بازار ایران. اطلاعات به صورت خودکار هر 30 ثانیه به‌روزرسانی می‌شود."
    }
    
    return render(request, 'index.html', context)