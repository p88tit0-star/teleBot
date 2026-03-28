import io
import requests
import numpy as np
from PIL import Image

class ImageEngine:
    # ضع مفتاح الـ API الخاص بك من موقع remove.bg هنا
    REMOVE_BG_API_KEY = "1N1x8ecxWDr6rHx76TPkcxg6"

    @staticmethod
    def remove_background(image_bytes: bytes) -> Image.Image:
        """مسح الخلفية بدقة عالية"""
        response = requests.post(
            'https://api.remove.bg/v1.0/removebg',
            files={'image_file': ('image.jpg', image_bytes)},
            data={
                'size': 'auto', 
                'type': 'product',
                'channels': 'rgba'
            },
            headers={'X-Api-Key': ImageEngine.REMOVE_BG_API_KEY},
        )
        if response.status_code == 200:
            return Image.open(io.BytesIO(response.content))
        else:
            raise Exception(f"خطأ في مسح الخلفية: {response.text}")

    @staticmethod
    def process_and_composite(product_pil, template_pil, config):
        """
        دمج المنتج بدون أي تعديلات أو فلاتر تحسين (فقط قص ووضع في مكان ثابت).
        """
        # 1. قص الحواف الشفافة الزائدة فقط (بدون أي تعديل على الألوان أو الحدة)
        bbox = product_pil.getbbox()
        if bbox:
            product_pil = product_pil.crop(bbox)
            
        # 2. تغيير الحجم ليناسب المنصة (Scale Only)
        target_w = config["fixed_width"]
        target_h = config["fixed_height"]
        
        pw, ph = product_pil.size
        ratio = min(target_w / pw, target_h / ph)
        new_w = int(pw * ratio)
        new_h = int(ph * ratio)
        
        # استخدام LANCZOS للحفاظ على جودة التصغير/التكبير فقط بدون إضافة فلاتر
        product_scaled = product_pil.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # 3. الدمج النهائي (بدون ظلال وبدون تحسينات)
        canvas = template_pil.copy().convert('RGBA')
        
        # إحداثيات وضع المنتج (قاعدة المنتج على المنصة)
        pos_x = config["center_x"] - (new_w // 2)
        pos_y = config["podium_y"] - new_h
        
        # دمج المنتج الخام (بدون أي فلاتر)
        canvas.alpha_composite(product_scaled, (pos_x, pos_y))
        
        return canvas.convert('RGB')
