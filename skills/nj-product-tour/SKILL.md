---
name: nj-product-tour
description: Turn a public product flow into a clickable offline walkthrough with verifiable hotspots.
---

# Product Tour

Pick one visitor goal and map each step to a visible outcome. Capture logged-out screens at one viewport with nj-web-capture. Exclude personal data, account menus and unapproved assets.

Start with examples/flyeng/index.html. Each scene stores the filename, label, public route, accent and hotspot list. Express each point as percentages of the actual image width and height. Link a point to a scene index. Keep any simulation separate from live actions.

Update the URL base, image list and number of scenes in build.py when adapting the example. Confirm every scene opens by keyboard, every link points to its intended live route and the file still works offline. Test one phone viewport and one desktop viewport. Show only a short preview in a README.
