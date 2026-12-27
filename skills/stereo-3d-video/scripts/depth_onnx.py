import sys, numpy as np, cv2, onnxruntime as ort
sess = ort.InferenceSession(__import__("os").environ.get("DEPTH_ONNX", "depth_anything_v2_vits.onnx"), providers=["CPUExecutionProvider"])
inp = sess.get_inputs()[0]; print(inp.name, inp.shape)
for src in sys.argv[1:]:
    im = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB); h, w = im.shape[:2]
    H, W = 518, 518
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    d = sess.run(None, {inp.name: x})[0].squeeze()
    d = (d - d.min()) / (d.max() - d.min())
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    out = src.replace(".png", "-depth.png"); cv2.imwrite(out, (d * 255).clip(0, 255).astype(np.uint8)); print(out)
