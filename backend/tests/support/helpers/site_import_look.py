"""Small offline look variants layered on the existing synthetic shop source."""
import json

from tests.support.helpers.site_import_shop import source


def look_source(variant="roles", split=True):
    bodies, assets, expected = source()
    for path in ("/?format=json", "/thanks?format=json"):
        page = json.loads(bodies[path])
        if split:
            for title in ("JOYCE ROBINS JEWELRY", "MARY SILVERWOOD ESTATE"):
                page["mainContent"] = page["mainContent"].replace("<p>" + title + "<br>", "<h2>" + title + "</h2><p>")
            for caption in ("Clouds, 21 x 29 inches, Pastel", "From Taos, 22 x 30 inches, Pastel"):
                page["mainContent"] = page["mainContent"].replace("<p>" + caption + "</p>", "<h2>" + caption + "</h2>")
        page["mainContent"] = page["mainContent"].replace("https://www.estate.example", "http://www.estate.example/archive?work=clouds#pastels")
        bodies[path] = json.dumps(page)
    face = "@font-face{font-family:'Ubuntu';src:url(https://fonts.invalid/not-downloaded.woff2)}"
    roles = "body,p{font-family:Ubuntu,sans-serif}h1,h2,h3{font-family:Ubuntu,sans-serif}.logo{font-family:Ubuntu,sans-serif}nav{font-family:Ubuntu,sans-serif}"
    if variant == "independent":
        roles = "body,p{font-family:'Unknown Artist Serif',serif}h1,h2,h3{font-family:Georgia,serif}.logo{font-family:Verdana,sans-serif}nav{font-family:'Trebuchet MS',sans-serif}"
    if variant == "face":
        roles = ""
    if variant == "variables":
        roles = (":root{--body-font-font-family:'Ubuntu';--heading-font-font-family:'Georgia';--site-title-font-font-family:'Verdana';--navigation-font-font-family:'Trebuchet MS'}"
                 "body{font-family:var(--body-font-font-family)}h3{font-family:var(--heading-font-font-family)}"
                 ".logo{font-family:var(--site-title-font-font-family)}nav{font-family:var(--navigation-font-font-family)}")
    css = "body{background:#fff;color:#444}a{color:#949494}a:hover{color:#73c3d3}h1,h2,h3{color:#707070}button,footer{background:#272727}"
    css += "header{text-align:left;display:flex;justify-content:space-between}.logo{text-transform:none;font-size:20px;font-weight:500;letter-spacing:0}nav{text-transform:none;letter-spacing:0;gap:20px}"
    if variant == "variables":
        css += "header{text-align:center;flex-direction:column}nav{text-transform:uppercase;letter-spacing:.08em}"
    if variant == "joyce":
        roles = ("body,h3,.site-title-font,.category-nav-font{font-family:proxima-nova,sans-serif}"
                 ".unused-nav a{font-family:Ubuntu}h2{font-family:Ubuntu}")
    bodies["/site.css"] = css + roles
    product = '<div class="sqs-block image-block"><a href="/latest"><img src="/pictures/necklace.jpg"></a></div>' if variant == "joyce" else ""
    header = bodies["/"].replace("<header>", '<header><div id="logo"><h1 class="logo site-title-font"><a href="/">joyce robins gallery</a></h1></div>')
    header = header.replace('class="main-nav"', 'class="main-nav category-nav-font"')
    bodies["/"] = ('<html><head><title>Old metadata</title><link rel="stylesheet" href="/site.css"><link rel="stylesheet" href="https://fonts.googleapis.com/never">'
                   '<link rel="stylesheet" href="https://assets.squarespace.com/universal/never"><style>' + face + '</style></head>'
                   '<body class="tweak site-title"><div id="site-wrapper">' + product + header + '<main><h3>Work</h3><p>Our shop.</p>'
                   + product + '</main></div></body></html>')
    return bodies, assets, expected
