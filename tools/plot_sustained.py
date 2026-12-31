"""Recreate the original SVG directly from data/throughput-320.csv; no plotting dependency."""
from pathlib import Path
import csv
R=Path(__file__).resolve().parents[1]
rows={x['config']:x for x in csv.DictReader((R/'data/throughput-320.csv').open())}
labels=[('v1-cold-serial','Reference · cold, 1 worker','#778aa3'),('v1-cold-matched','Original actor · cold, 10 workers','#6e99b6'),('v1-warm-matched','Original actor · warm, 10 workers','#28c69d'),('vision-warm-matched','Exact vision · warm, 10 workers','#a3ade8'),('v2-warm-matched','Fast motion · warm, 10 workers','#fdaf70')]
p=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 358" role="img" aria-labelledby="title desc"><title id="title">Successful episodes per second</title><desc id="desc">Complete 500-step manipulation episodes on the same 320 starts. The cold serial reference is 4.83 and the warm original-policy ten-worker configuration is 57.06 successes per second.</desc><rect width="1000" height="358" rx="18" fill="#0d1827"/><g font-family="system-ui, sans-serif"><text x="34" y="37" fill="#43d3b2" font-size="13" font-weight="700" letter-spacing="2">SUSTAINED ROLLOUTS  /  FULL HORIZON</text><text x="34" y="74" fill="#edf6fa" font-size="26" font-weight="700">Successful episodes per second</text><text x="34" y="100" fill="#a4b6c9" font-size="14">320 paired stream episodes · 500 native steps each · median of 3 interleaved runs</text>''']
for i,(k,label,color) in enumerate(labels):
 x=rows[k];val=float(x['median_successful_eps']);y=140+i*38
 p.append(f'<text x="34" y="{y}" fill="#e0e9ee" font-size="15">{label}</text><rect x="373" y="{y-13}" width="484" height="15" rx="7" fill="#1d3046"/><rect x="373" y="{y-13}" width="{val*8:.2f}" height="15" rx="7" fill="{color}"/><text x="938" y="{y}" text-anchor="end" fill="{color}" font-size="17" font-weight="700">{val:.2f}</text>')
p.append('<path d="M34 311h932" stroke="#2d3e51"/><text x="34" y="336" font-size="13" fill="#adc0d0">Warm context + parallelism raises throughput; this is not a 12× single-robot latency claim.</text></g></svg>')
(R/'media/throughput.svg').write_text(''.join(p)+'\n')
