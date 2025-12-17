# یک فایل جدید در app خود ایجاد کنید مثلاً: your_app/templatetags/num_filters.py

from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def to_persian_num(value):
    """تبدیل اعداد انگلیسی به فارسی"""
    if value is None:
        return ''
    
    # تبدیل به رشته
    str_value = str(value)
    
    # جداکننده هزارگان به فارسی
    if isinstance(value, (int, float)):
        try:
            # برای اعداد اعشاری
            if isinstance(value, float):
                parts = str_value.split('.')
                int_part = parts[0]
                dec_part = parts[1] if len(parts) > 1 else ''
                
                # افزودن جداکننده هزارگان
                int_part = f"{int(int_part):,}".replace(',', '٬')
                
                # تبدیل ارقام
                persian_digits = '۰۱۲۳۴۵۶۷۸۹'
                arabic_to_persian = {
                    '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
                    '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'
                }
                
                # تبدیل اعداد انگلیسی به فارسی
                for eng, per in arabic_to_persian.items():
                    int_part = int_part.replace(eng, per)
                    dec_part = dec_part.replace(eng, per) if dec_part else dec_part
                
                return f"{int_part}{'.' + dec_part if dec_part else ''}"
            else:
                # برای اعداد صحیح
                int_part = f"{int(value):,}".replace(',', '٬')
                persian_digits = '۰۱۲۳۴۵۶۷۸۹'
                arabic_to_persian = {
                    '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
                    '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'
                }
                
                for eng, per in arabic_to_persian.items():
                    int_part = int_part.replace(eng, per)
                
                return int_part
        except:
            return str_value
    
    # برای رشته‌ها
    persian_digits = '۰۱۲۳۴۵۶۷۸۹'
    arabic_to_persian = {
        '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
        '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'
    }
    
    result = str_value
    for eng, per in arabic_to_persian.items():
        result = result.replace(eng, per)
    
    return result

@register.filter
def format_price(value):
    """قالب‌بندی قیمت با جداکننده هزارگان فارسی"""
    if value is None:
        return ''
    
    try:
        num = float(value)
        
        # اگر عدد کوچک است (مثل ارزهای دیجیتال که قیمت دلاری دارند)
        if num < 1000:
            formatted = f"{num:,.2f}"
        else:
            formatted = f"{num:,.0f}"
        
        # تبدیل جداکننده‌ها و ارقام
        formatted = formatted.replace(',', '٬').replace('.', '٫')
        
        # تبدیل ارقام انگلیسی به فارسی
        persian_nums = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
        formatted = formatted.translate(persian_nums)
        
        return mark_safe(formatted)
    except:
        return str(value)