import os
from PIL import Image

class TemplateGenerator:
    """
    تحديد أبعاد ومكان ثابت للمنتج فوق المنصة البيضاء لضمان الثبات التام.
    """
    
    def __init__(self, templates_dir: str = "assets/templates"):
        self.templates_dir = templates_dir
        
        # الإحداثيات مصممة لتناسب المنصة البيضاء في صورتك (1080x1080)
        self.config = {
            "template_1": {
                "path": os.path.join(templates_dir, "generic.png"),
                "podium_y": 1150,  # هذا هو السطح الأبيض للمنصة
                "center_x": 540,  # منتصف الصورة
                "fixed_width": 750, # العرض الثابت المطلوب (يتم تكبير أو تصغير المنتج لهذا الحجم)
                "fixed_height": 900 # الارتفاع الثابت المطلوب (يتم تكبير أو تصغير المنتج لهذا الحجم)
            },
            "template_2": {
                "path": os.path.join(templates_dir, "special_offer.png"),
                "podium_y": 790,
                "center_x": 540,
                "fixed_width": 600,
                "fixed_height": 650
            }
        }

    def get_template(self, template_id: str) -> Image.Image:
        """تحميل القالب كصورة RGB"""
        config = self.config.get(template_id)
        if not config or not os.path.exists(config["path"]):
            # إنشاء قالب أبيض بسيط في حال عدم وجود الصورة
            return Image.new('RGB', (1080, 1080), (255, 255, 255))
            
        return Image.open(config["path"]).convert('RGB')

    def get_config(self, template_id: str) -> dict:
        """الحصول على إعدادات المنصة الثابتة لكل قالب"""
        return self.config.get(template_id)
