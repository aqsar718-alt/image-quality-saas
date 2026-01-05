import cv2
import numpy as np
import requests
import os

class ImageEnhancer:
    def __init__(self):
        self.model_name = "FSRCNN_x3.pb"
        self.model_url = "https://raw.githubusercontent.com/Saafke/FSRCNN_Tensorflow/master/models/FSRCNN_x3.pb"
        self._ensure_model_exists()
        
    def _ensure_model_exists(self):
        """Downloads the Lightweight Super Resolution Model if not present."""
        if not os.path.exists(self.model_name):
            try:
                print(f"Downloading {self.model_name}...")
                response = requests.get(self.model_url)
                if response.status_code == 200:
                    with open(self.model_name, "wb") as f:
                        f.write(response.content)
            except Exception as e:
                print(f"Failed to download model: {e}")

    def fix_brightness(self, image_cv):
        """
        Auto-corrects brightness using CLAHE (Contrast Limited Adaptive Histogram Equalization)
        for detailed contrast improvement, or Gamma Correction for global brightness.
        """
        # Convert to LAB color space
        lab = cv2.cvtColor(image_cv, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L-channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        cl = clahe.apply(l)
        
        # Merge and convert back
        limg = cv2.merge((cl, a, b))
        final = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
        return final

    def enhance_resolution(self, image_cv):
        """
        Uses OpenCV's DNN Super Resolution (FSRCNN) to upscale image 3x.
        Falls back to Bicubic interpolation + Unsharp Mask if model fails.
        """
        try:
            # Initialize DNN SuperRes
            sr = cv2.dnn_superres.DnnSuperResImpl_create()
            
            if os.path.exists(self.model_name):
                sr.readModel(self.model_name)
                sr.setModel("fsrcnn", 3) # 3x upscale
                result = sr.upsample(image_cv)
                return result
            else:
                raise Exception("Model file not found")
                
        except Exception as e:
            print(f"AI Upscale failed, using fallback: {e}")
            # Fallback: Bicubic Resize 2x
            h, w = image_cv.shape[:2]
            scaled = cv2.resize(image_cv, (w*2, h*2), interpolation=cv2.INTER_CUBIC)
            return self.sharpen_image(scaled)

    def sharpen_image(self, image_cv):
        """
        Applies Unsharp Masking to sharpen details.
        """
        gaussian = cv2.GaussianBlur(image_cv, (0, 0), 2.0)
        unsharp_image = cv2.addWeighted(image_cv, 1.5, gaussian, -0.5, 0, image_cv)
        return unsharp_image

    def process_all(self, image_cv):
        """
        Runs the full enhancement pipeline.
        """
        img = self.fix_brightness(image_cv)
        img = self.enhance_resolution(img) # This also sharpens if fallback used
        # If AI upscale was used, we might still want a subtle sharpen? 
        # FSRCNN is usually soft. Let's add a light sharpen.
        img = self.sharpen_image(img)
        return img
