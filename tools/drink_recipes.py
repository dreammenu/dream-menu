"""v147 (19 Dec 2026): a typical make-up for each drink that has a page on the site.

Written by Dream Menu from general knowledge of how these drinks are usually made. It is not guest data and has not been
checked with venues. Keyed by the drink page's slug. Same shape as the dish recipes the generator carries:
core (everything in it), mn (what it is built on), usual (what it is often served with), m (how it is made),
rg (the wholesale ranges it draws on), al (allergens it usually carries; for range planning only, never for labelling).
There is no price here: the menus on file are food menus, so no drink prices have been read.
"""
def _d(core, mn, m, rg, usual=(), al=(), alu=()):
    return dict(core=list(core), mn=list(mn), usual=list(usual), m=m, rg=list(rg), al=list(al), alu=list(alu))

DRINKS = {
    # soft drinks
    'coke-and-diet-coke': _d(['cola'], ['cola'], 'pour', ['Soft drinks'], usual=['ice', 'lemon']),
    'coffee': _d(['coffee'], ['coffee'], 'brew', ['Hot drinks'], usual=['milk'], alu=['milk']),
    'mocktails-and-alcohol-free': _d(['fruit juice', 'soda water', 'sugar syrup', 'citrus'], ['fruit juice'], 'shake', ['Soft drinks', 'Fruit and veg']),
    'irn-bru': _d(['Irn-Bru'], ['Irn-Bru'], 'pour', ['Soft drinks'], usual=['ice']),
    'lemonade': _d(['lemonade'], ['lemonade'], 'pour', ['Soft drinks'], usual=['ice', 'lemon']),
    'tea': _d(['tea'], ['tea'], 'brew', ['Hot drinks'], usual=['milk'], alu=['milk']),
    'fresh-juice': _d(['fresh fruit'], ['fresh fruit'], 'press', ['Fruit and veg']),
    'italian-and-craft-soda': _d(['flavoured soda'], ['flavoured soda'], 'pour', ['Soft drinks'], usual=['ice']),
    'milkshake': _d(['milk', 'ice cream'], ['milk', 'ice cream'], 'blend', ['Dairy and eggs', 'Ice cream'], al=['milk']),
    'water': _d(['still or sparkling water'], ['still or sparkling water'], 'pour', ['Soft drinks']),
    'cream-soda-and-root-beer': _d(['cream soda or root beer'], ['cream soda or root beer'], 'pour', ['Soft drinks'], usual=['ice']),
    # alcoholic drinks
    'margarita': _d(['tequila', 'orange liqueur', 'lime', 'salt'], ['tequila'], 'shake', ['Spirits', 'Liqueurs', 'Fruit and veg']),
    'lager-and-beer': _d(['lager or beer'], ['lager or beer'], 'draught', ['Beer and cider'], al=['gluten']),
    'house-and-other-cocktails': _d(['spirits', 'liqueurs', 'citrus', 'sugar syrup'], ['spirits'], 'mix', ['Spirits', 'Liqueurs', 'Fruit and veg']),
    'whisky': _d(['Scotch whisky'], ['Scotch whisky'], 'neat', ['Spirits'], usual=['water', 'ice']),
    'red-wine': _d(['red wine'], ['red wine'], 'pour', ['Wine'], al=['sulphites']),
    'martini': _d(['gin or vodka', 'dry vermouth'], ['gin or vodka'], 'stir', ['Spirits', 'Vermouth and aperitifs'], usual=['olive or lemon twist'], al=['sulphites']),
    'white-wine': _d(['white wine'], ['white wine'], 'pour', ['Wine'], al=['sulphites']),
    'champagne-and-fizz': _d(['sparkling wine'], ['sparkling wine'], 'pour', ['Wine'], al=['sulphites']),
    'spritz': _d(['bitter aperitif', 'prosecco', 'soda water'], ['bitter aperitif', 'prosecco'], 'build', ['Vermouth and aperitifs', 'Wine', 'Soft drinks'], usual=['orange'], al=['sulphites']),
    'guinness-and-stout': _d(['stout'], ['stout'], 'draught', ['Beer and cider'], al=['gluten']),
    'negroni': _d(['gin', 'sweet vermouth', 'bitter aperitif'], ['gin'], 'stir', ['Spirits', 'Vermouth and aperitifs'], usual=['orange'], al=['sulphites']),
    'old-fashioned': _d(['bourbon or rye whiskey', 'sugar', 'bitters'], ['bourbon or rye whiskey'], 'stir', ['Spirits'], usual=['orange twist']),
}
