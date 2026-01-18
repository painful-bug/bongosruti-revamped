# Source - https://stackoverflow.com/a
# Posted by Jeru Luke
# Retrieved 2026-01-18, License - CC BY-SA 4.0

import cv2
from easyocr import Reader

reader = Reader(["bn"])
img_path = "bangla_test.jpg"
crop_img = cv2.imread(img_path)
# input is the cropped image
results = reader.readtext(img_path)

# convert to LAB space
lab = cv2.cvtColor(crop_img, cv2.COLOR_BGR2LAB)

# threshold on A-channel
r, th = cv2.threshold(lab[:, :, 1], 125, 255, cv2.THRESH_BINARY_INV)

# create copy of cropped image
crop_img2 = crop_img.copy()

# draw only first 5 results for clarity
# borrowed from: https://pyimagesearch.com/2020/09/14/getting-started-with-easyocr-for-optical-character-recognition/
for bbox, text, prob in results[:5]:
    (tl, tr, br, bl) = bbox
    tl = (int(tl[0]), int(tl[1]))
    tr = (int(tr[0]), int(tr[1]))
    br = (int(br[0]), int(br[1]))
    bl = (int(bl[0]), int(bl[1]))
    crop_img2 = cv2.rectangle(crop_img2, tl, br, (0, 0, 255), 3)
    crop_img2 = cv2.putText(
        crop_img2,
        text,
        (tl[0], tl[1] - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.1,
        (0, 0, 0),
        5,
    )

cv2.imshow("test", crop_img2)
cv2.waitKey(0)
cv2.destroyAllWindows()
