"""SD1.5 anime images (AAM AnyLora AnimeMix + LCM-LoRA, 6 steps). CPU-friendly.
env: PROMPTS=prompts.json ({name: prompt}) OUTDIR=dir SEED=int W=896 H=504
Characters: write ALI / HAMZA in prompts; they are expanded below. Skips existing files. Prints ALLDONE.
"""
import os, json, gc, torch
from diffusers import StableDiffusionPipeline, LCMScheduler
ALI = "south asian boy, 11 years old, short black hair, green hoodie, curious big eyes"
HAM = "south asian young man, 30 years old, clean shaven, mustard yellow jacket, calm wise face"
STYLE = "anime style illustration, vibrant colors, cinematic lighting, detailed background, sharp focus, masterpiece, best quality"
NEG = "lowres, bad anatomy, bad hands, text, watermark, logo, signature, blurry, extra fingers, deformed, ugly, nsfw, beard, letters, words"
P = json.load(open(os.environ['PROMPTS'])); OUT = os.environ['OUTDIR']; os.makedirs(OUT, exist_ok=True)
SEED = int(os.environ.get('SEED', 7)); W = int(os.environ.get('W', 896)); H = int(os.environ.get('H', 504))
todo = [(k, v) for k, v in P.items() if not os.path.exists(f'{OUT}/{k}.png')]
if todo:
    torch.set_num_threads(2)
    p = StableDiffusionPipeline.from_pretrained('Lykon/AAM_AnyLora_AnimeMix', torch_dtype=torch.float32, safety_checker=None, requires_safety_checker=False)
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    p.load_lora_weights('latent-consistency/lcm-lora-sdv1-5', weight_name='pytorch_lora_weights.safetensors'); p.fuse_lora(); p.unload_lora_weights()
    p.vae.enable_tiling(); p.enable_attention_slicing(); gc.collect()
    for i, (k, v) in enumerate(todo):
        pr = v.replace('ALI', ALI).replace('HAMZA', HAM)
        g = torch.Generator().manual_seed(SEED + i)
        img = p(prompt=f'{pr}, {STYLE}', negative_prompt=NEG, num_inference_steps=6, guidance_scale=1.5, width=W, height=H, generator=g).images[0]
        img.save(f'{OUT}/{k}.png'); print(k, flush=True); gc.collect()
print('ALLDONE', flush=True)
