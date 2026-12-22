"""Presentation for featured products. Photos and product names stay in the catalogue."""

SCENES = {
    "mini-candy": (
        "mini",
        "A rainbow of tiny treats in shiny twists, made in Pakistan by Novella Foods.",
    ),
    "eclair-delvor": (
        "delvor",
        "Five jewel-toned wrappers. One signature Eclair toffee. Unwrap the Delvor collection.",
    ),
    "love-candy": (
        "love",
        "A little pink parcel with a big red heart. A sweet way to say you’re thinking of someone.",
    ),
    "kesh-candy": (
        "kesh",
        "A colourful mix of individually wrapped fruit candies. Pick a colour and unwrap a surprise.",
    ),
    "monstix": (
        "monstix",
        "Pick your sour chewy stick. Green Apple, Blueberry or Strawberry?",
    ),
    "aiteen-candy": ("aiteen", "Meet Aiteen Candy from Novella Foods in Pakistan."),
    "fruitz-9999": (
        "fruitz",
        "Six colours, one golden pouch. Which Fruitz toffee will you unwrap first?",
    ),
}


def product_scene(product):
    theme, caption = SCENES.get(
        product.slug, ("classic", "Discover the Novella Foods collection.")
    )
    first, _, last = product.name.partition(" ")
    return {
        "product": product,
        "theme": theme,
        "first": first,
        "last": last,
        "caption": (
            caption if theme != "classic" else product.description[:120] or caption
        ),
        "backdrop": (
            theme if theme in {"mini", "delvor", "love", "kesh", "fruitz"} else None
        ),
    }
