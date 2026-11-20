from pathlib import Path
import pandas as pd,json
root=Path(__file__).resolve().parent
records=pd.read_csv(root/'datos_fix_inpc.csv').to_dict('records')
base=(root/'dashboard_template.html').read_text(encoding='utf-8')
js=(root/'dashboard_math.js').read_text(encoding='utf-8')+'\nconst DATA='+json.dumps(records,ensure_ascii=False,separators=(',',':'))+';\n'+(root/'dashboard_ui.js').read_text(encoding='utf-8')
(root/'dashboard.html').write_text(base.replace('<!--INLINE_SCRIPT-->', '<script>\n'+js+'\n</script>'),encoding='utf-8')
print(root/'dashboard.html')
