import json,subprocess,sys
# usage: mux.py video.mp4 lines.json out.mp4  lines:[{start,audio,text}]
v,lj,out=sys.argv[1],sys.argv[2],sys.argv[3]
lines=json.load(open(lj))
inp=["ffmpeg","-y","-i",v]; fc=[]
for i,l in enumerate(lines):
 inp+=["-i",l["audio"]]; fc.append(f"[{i+1}:a]adelay={int(l['start']*1000)}|{int(l['start']*1000)}[a{i}]")
fc.append("".join(f"[a{i}]" for i in range(len(lines)))+f"amix=inputs={len(lines)}:normalize=0[aout]")
subprocess.run(inp+["-filter_complex",";".join(fc),"-map","0:v","-map","[aout]","-c:v","copy",out],check=True)
