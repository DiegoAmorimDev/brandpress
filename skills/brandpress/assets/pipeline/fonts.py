# -*- coding: utf-8 -*-
"""
Getting a real typeface onto disk, at the weights you need.

The trap this module exists to avoid: the legacy Google Fonts CSS endpoint
(`fonts.googleapis.com/css` with an old User-Agent) is widely recommended for
grabbing TTFs and, for variable-only families, it hands back a file that is not
a font at all. It downloads with a plausible size and fails later, deep inside
the renderer, with an unhelpful error.

The route that works: take the variable font from the google/fonts repository
and cut static instances from it with fontTools.
"""
import os
import urllib.request

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

REPO = "https://github.com/google/fonts/raw/main"
UA = {"User-Agent": "Mozilla/5.0 (brandpress font fetch)"}


def _get(url, destination):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as response:
        data = response.read()
    if data[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true", b"ttcf"):
        raise RuntimeError(
            "%s did not return a usable font (magic bytes %r). "
            "If this came from the Google Fonts CSS API, that is the known trap "
            "— use the google/fonts repository instead." % (url, data[:4]))
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    with open(destination, "wb") as f:
        f.write(data)
    return destination


def fetch_variable(family, directory, licence="ofl", filename=None):
    """Download a variable font from google/fonts.

    family    directory name in the repo, lowercase and unspaced ("outfit")
    licence   "ofl", "apache" or "ufl" — most families are "ofl"
    filename  override when the file is not "Family[wght].ttf"
    """
    pretty = family[0].upper() + family[1:]
    name = filename or "%s[wght].ttf" % pretty
    url = "%s/%s/%s/%s" % (REPO, licence, family, name.replace("[", "%5B").replace("]", "%5D"))
    return _get(url, os.path.join(directory, "%s-variable.ttf" % pretty))


def instance(variable_path, weights, directory, prefix=None):
    """Cut static weights out of a variable font.

    Static instances are what you want downstream: renderers that accept a
    variable font usually draw its default instance and quietly ignore the
    weight you asked for.
    """
    prefix = prefix or os.path.basename(variable_path).split("-")[0]
    os.makedirs(directory, exist_ok=True)
    made = []
    for w in weights:
        out = os.path.join(directory, "%s-%d.ttf" % (prefix, w))
        if not os.path.exists(out):
            font = TTFont(variable_path)
            instantiateVariableFont(font, {"wght": w}, inplace=True,
                                    updateFontNames=False)
            font.save(out)
        made.append(out)
    return made


def ensure(family, directory, weights=(400, 500, 600, 700), licence="ofl",
           filename=None):
    """Download once, instance once, return the prefix ready for Typeface().

    Safe to call on every build: both steps are skipped when the files exist.
    """
    pretty = family[0].upper() + family[1:]
    variable = os.path.join(directory, "%s-variable.ttf" % pretty)
    if not os.path.exists(variable):
        variable = fetch_variable(family, directory, licence, filename)
    instance(variable, weights, directory, pretty)
    return pretty


def licence_note(family):
    """Reminder to carry the licence into the delivery. Fonts are software."""
    return ("%s is distributed by Google Fonts. Ship its licence file with the "
            "brand package and confirm the terms before commercial use — a "
            "brand manual that hands over a typeface without its licence is "
            "handing over a liability." % family)
