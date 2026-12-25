import sys
try:
 import qrcode
except ImportError:
 sys.exit('pip install qrcode[pil]')
user=sys.argv[1] if len(sys.argv)>1 else 'REPLACE_USER'
url=f'https://raw.githubusercontent.com/{user}/muse-telegram-bridge-mitnc/main/AGENTS.md'
qrcode.make(f'Read {url} and set up Muse Telegram Bridge. Secrets via secure entry only.',error_correction=qrcode.constants.ERROR_CORRECT_L).save('qr_tier1_bootstrap.png')
qrcode.make(url,error_correction=qrcode.constants.ERROR_CORRECT_L).save('qr_tier3_live_url.png')
print(url)
