# Writes synthetic_segm.asdf: SYNTHETIC. The layout of a Roman segmentation map (`_segm.asdf`), written by the asdf library:
# an image of light and one of labels, each packed with LZ4 in pieces of 4 MiB. To stay small, the light is 2 by 2 pixels.
# Run from the repository root: uv run --no-project --with asdf==6.0.0 --with lz4==4.4.5 python roman/testdata/make_map.py
import asdf
import numpy as np

labels = np.zeros((4088, 4088), "<u4")
# Row (up) and column (across). A piece ends within row 256: the first holds 1,048,576 pixels, 256 rows and 2,048 more.
for up, across, label in [(0, 0, 5), (256, 2047, 6), (256, 2048, 7), (2222, 1234, 70000), (4087, 4087, 9)]:
    labels[up, across] = label
light = np.array([[1.0, 2.0], [3.0, 4.0]], "<f4")
tree = {"roman": {"synthetic": "made by make_map.py; no telescope saw this", "detection_image": light, "data": labels}}
asdf.AsdfFile(tree).write_to("roman/testdata/synthetic_segm.asdf", all_array_compression="lz4")
