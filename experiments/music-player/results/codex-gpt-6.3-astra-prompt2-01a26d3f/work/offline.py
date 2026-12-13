# Local files cannot normally be uploaded directly to WebGL from a file: origin.
from pathlib import Path
from base64 import b64encode
with Path("vendor/file-textures.js").open("w") as script:
    script.write("window.fileTextures={\n")
    for name in ["background", "checkerboard"]:
        png = (Path("assets") / (name+".png")).read_bytes()
        script.write(f'{name}:"data:image/png;base64,{b64encode(png).decode()}",\n')
    script.write("};\n")
