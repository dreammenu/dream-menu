# (course, sheet row, new category code). Reviewed by hand on 26 Nov 2026 against the answer text.
S='Starter'; M='Main'; D='Side'; P='Dessert'
R = [
# Starters
('s',642,'Pasta starter (cacio e pepe, small pasta)'),('s',665,'Pasta starter (cacio e pepe, small pasta)'),
('s',621,'Lentil / pea / veg soup'),('s',801,'Lentil / pea / veg soup'),('s',679,'Lentil / pea / veg soup'),('s',616,'Lentil / pea / veg soup'),
('s',589,'Salad (other)'),
('s',98,'Sushi'),('s',973,'Sushi'),('s',223,'Sushi'),('s',413,'Sushi'),('s',442,'Sushi'),('s',522,'Sushi'),('s',645,'Sushi'),('s',1074,'Sushi'),
('s',650,'Steak tartare / carpaccio'),('s',252,'Steak tartare / carpaccio'),
('s',1193,'Ceviche / crudo / raw fish'),('s',1026,'Pate / terrine / foie gras'),
('s',513,'Fish (other)'),('s',786,'Fish (other)'),('s',1102,'Fish (other)'),
('s',110,'Chaat / Indian street food'),('s',80,'Chaat / Indian street food'),
('s',187,'Tapas / small plates selection'),('s',231,'Tapas / small plates selection'),('s',777,'Tapas / small plates selection'),('s',519,'Tapas / small plates selection'),('s',632,'Tapas / small plates selection'),('s',902,'Tapas / small plates selection'),
('s',913,'Beef (other)'),('s',433,'Beef (other)'),
('s',778,'Mushrooms'),('s',1111,'Crab'),('s',1083,'Sourdough / bread and butter'),('s',362,'Sourdough / bread and butter'),('s',1052,'Sourdough / bread and butter'),('s',1154,'Sourdough / bread and butter'),
('s',417,'Salt and chilli chicken'),('s',736,'Fried chicken / tenders / karaage'),('s',654,'Chicken (other)'),
('s',446,'Ramen / pho / noodle soup'),('s',298,'Ramen / pho / noodle soup'),('s',343,'Ramen / pho / noodle soup'),('s',922,'Ramen / pho / noodle soup'),('s',1139,'Soup (other)'),
('s',567,'Vegetable starters (other)'),('s',341,'Vegetable starters (other)'),('s',368,'Vegetable starters (other)'),('s',983,'Vegetable starters (other)'),('s',518,'Vegetable starters (other)'),('s',933,'Vegetable starters (other)'),('s',1149,'Vegetable starters (other)'),
('s',427,'Caprese / tomato salad'),('s',618,'Caprese / tomato salad'),('s',408,'Arancini'),
('s',323,'Cheese (other)'),('s',1161,'Cheese (other)'),('s',1183,'Cheese (other)'),('s',153,'Bruschetta / toast'),('s',611,'Charcuterie / antipasti board'),('s',966,'Croquettes / croquetas'),
('s',47,'Spring rolls / summer rolls'),('s',662,'Spring rolls / summer rolls'),('s',370,'Dumplings / gyoza / dim sum'),('s',273,'Dumplings / gyoza / dim sum'),('s',981,'Dumplings / gyoza / dim sum'),
('s',232,'Chicken satay / skewers'),('s',484,'Chicken satay / skewers'),
('s',345,'Bruschetta / toast'),('s',623,'Bruschetta / toast'),('s',346,'Bruschetta / toast'),('s',1028,'Bruschetta / toast'),
('s',564,'Other'),('s',685,'Croquettes / croquetas'),('s',955,'Charcuterie / antipasti board'),('s',1167,'Charcuterie / antipasti board'),
('s',348,'Other'),('s',432,'Other'),('s',832,'Smoked salmon / cured fish'),('s',806,'Hummus / dips / falafel'),('s',1173,'Fried lasagne / lasagne fritta'),
('s',28,'Ramen / pho / noodle soup'),('s',906,'Ramen / pho / noodle soup'),
# Mains
('m',589,'Lamb shoulder / leg / rump'),('m',173,'Tacos'),('m',929,'Tacos'),('m',1210,'Curry (other)'),
('m',235,'Sunday roast / roast dinner'),('m',594,'Sunday roast / roast dinner'),('m',687,'Steak (unspecified cut)'),
('m',138,'Curry (other)'),('m',258,'Curry (other)'),('m',474,'Curry (other)'),('m',646,'Curry (other)'),('m',370,'Curry (other)'),('m',467,'Curry (other)'),('m',165,'Chicken (other)'),('m',754,'Sandwich / toastie'),
('m',494,'Curry (other)'),('m',858,'Curry (other)'),('m',1157,'Curry (other)'),('m',366,'Curry (other)'),('m',653,'Curry (other)'),
('m',369,'Fish (other)'),('m',738,'Fish (other)'),('m',941,'Fish (other)'),('m',956,'Fish (other)'),('m',1117,'Fish (other)'),('m',795,'Fish (other)'),('m',1133,'Donburi / teriyaki / Japanese'),
('m',323,'Lamb curry (rogan josh, karahi)'),('m',1049,'Lamb curry (rogan josh, karahi)'),('m',497,'Curry (other)'),('m',1065,'Curry (other)'),
('m',619,'Pork (other)'),('m',701,'Burger (other)'),('m',150,'Burger (other)'),('m',145,'Tapas / small plates'),('m',1265,'Tapas / small plates'),('m',631,'Tapas / small plates'),
('m',156,'Pizza (other)'),('m',461,'Pizza (other)'),('m',648,'Pizza (other)'),('m',995,'Pizza (other)'),('m',1122,'Pizza (other)'),('m',244,'Pasta (other)'),('m',452,'Pasta (other)'),('m',734,'Pasta (other)'),('m',543,'Pasta (other)'),
('m',977,'Ethiopian / African'),('m',445,'Lamb (other)'),('m',104,'Lamb (other)'),('m',1015,'Lamb (other)'),('m',1081,'Lamb (other)'),('m',932,'Lamb (other)'),('m',809,'Rack of lamb / lamb chops'),
('m',88,'Thai curry (green, red, massaman)'),('m',161,'Thai curry (green, red, massaman)'),('m',812,'Thai curry (green, red, massaman)'),('m',585,'Thai curry (green, red, massaman)'),
('m',321,'Noodles (other)'),('m',1000,'Noodles (other)'),('m',220,'Noodles (other)'),
('m',821,'Thai dishes (other)'),('m',1069,'Thai dishes (other)'),('m',1163,'Thai dishes (other)'),('m',1211,'Thai dishes (other)'),('m',264,'Thai dishes (other)'),
('m',696,'Duck'),('m',55,'Kebab / souvlaki / gyros'),('m',115,'Kebab / souvlaki / gyros'),('m',255,'Kebab / souvlaki / gyros'),('m',1050,'Kebab / souvlaki / gyros'),('m',110,'Sandwich / toastie'),
('m',223,'Pork (other)'),('m',289,'Pork (other)'),('m',828,'Pork (other)'),('m',868,'Pork (other)'),('m',726,'Pork (other)'),('m',1165,'Pork (other)'),('m',1088,'Chinese dishes (other)'),('m',95,'Chinese dishes (other)'),('m',527,'Chinese dishes (other)'),
('m',186,'Katsu curry'),('m',381,'Seafood platter'),('m',886,'Fish (other)'),('m',1106,'Seafood platter'),
('m',391,'Caribbean'),('m',510,'Ragu / bolognese'),('m',736,'Ragu / bolognese'),('m',966,'Ragu / bolognese'),('m',1086,'Ragu / bolognese'),('m',807,'Dal / dhal'),('m',905,'Vegetarian / vegan main'),
('m',931,'Soup / stew'),('m',1040,'Soup / stew'),('m',1162,'Beef (other)'),('m',630,'Beef (other)'),('m',209,'Beef (other)'),('m',555,'Beef (other)'),('m',1002,'Beef (other)'),('m',1220,'Venison'),
('m',222,'Game birds (pigeon, grouse, pheasant)'),('m',233,'Roast chicken'),('m',654,'Other'),
('m',459,'Chicken (other)'),('m',595,'Amatriciana / arrabbiata / tomato pasta'),('m',580,'Amatriciana / arrabbiata / tomato pasta'),('m',657,'Amatriciana / arrabbiata / tomato pasta'),
('m',420,'Chateaubriand / cote de boeuf / T-bone'),('m',639,'Chateaubriand / cote de boeuf / T-bone'),('m',194,'Sandwich / toastie'),
('m',402,'Truffle pasta'),('m',819,'Wagyu'),('m',484,'Fillet steak'),('m',1259,'Short rib / braised beef'),('m',460,'Steak (unspecified cut)'),
# Sides
('d',741,'Other'),('d',1001,'Other'),
('d',57,'Greek / tomato salad'),('d',115,'Greek / tomato salad'),('d',749,'Greek / tomato salad'),('d',842,'Greek / tomato salad'),('d',956,'Greek / tomato salad'),
('d',77,'Croquettes / croquetas'),('d',329,'Creamed spinach / greens'),
('d',348,'Chicken wings'),('d',412,'Chicken wings'),('d',584,'Chicken wings'),('d',708,'Chicken wings'),('d',797,'Chicken wings'),('d',854,'Chicken wings'),('d',863,'Chicken wings'),('d',909,'Chicken wings'),('d',932,'Chicken wings'),('d',1040,'Chicken wings'),('d',1074,'Chicken wings'),('d',319,'Chicken wings'),
('d',304,'Caesar salad'),('d',1070,'Caesar salad'),('d',1180,'Caesar salad'),('d',36,'Korean / Japanese small dishes'),('d',191,'Korean / Japanese small dishes'),
('d',642,'Bao buns'),('d',852,'Sourdough / bread and butter'),('d',880,'Other'),('d',1128,'Dumplings / gyoza / wontons'),('d',1148,'Dumplings / gyoza / wontons'),('d',1208,'Side / house salad'),
('d',521,'Potatoes (other)'),('d',681,'Sourdough / bread and butter'),
('d',93,'Potatoes (other)'),('d',261,'Potatoes (other)'),('d',1039,'Potatoes (other)'),('d',718,'Patatas bravas'),('d',946,'Patatas bravas'),('d',1117,'Patatas bravas'),('d',1212,'Patatas bravas'),
('d',503,'Kimchi / pickles'),('d',646,'Kimchi / pickles'),('d',763,'Kimchi / pickles'),('d',1084,'Kimchi / pickles'),('d',1035,'Kimchi / pickles'),('d',785,'Kimchi / pickles'),('d',984,'Kimchi / pickles'),('d',1047,'Cheese (other)'),('d',403,'Other'),('d',698,'Potatoes (other)'),
('d',592,'Skinny / French fries'),('d',1134,'Other'),('d',825,'Cauliflower (other)'),('d',1089,'Cheese (other)'),('d',717,'Sourdough / bread and butter'),
('d',163,'Halloumi'),('d',1210,'Halloumi'),('d',1221,'Halloumi'),('d',167,'Mozzarella sticks / fried cheese'),('d',531,'Sauces (peppercorn, bearnaise)'),('d',819,'Fried fish / whitebait / seafood'),
('d',156,'Pasta'),('d',360,'Mac and cheese'),('d',465,'Mac and cheese'),('d',782,'Mac and cheese'),('d',572,'Loaded / dirty fries'),
('d',306,'Sourdough / bread and butter'),('d',735,'Sourdough / bread and butter'),('d',1145,'Sourdough / bread and butter'),
('d',262,'Spring rolls'),('d',370,'Other'),('d',497,'Other'),('d',604,'Hummus / dips'),('d',769,'Potatoes (other)'),('d',1153,'Potatoes (other)'),('d',1209,'Loaded / dirty fries'),
('d',86,'Sourdough / bread and butter'),('d',716,'Coleslaw'),('d',1025,'Chaat'),('d',939,'Padron peppers'),('d',986,'Naan / roti / paratha'),('d',1034,'Loaded / dirty fries'),
('d',7,'Other'),('d',279,'Other'),('d',133,'Potatoes (other)'),('d',1138,'Potatoes (other)'),('d',1121,'Other'),('d',1229,'Nachos'),
('d',37,'Mash / pomme puree'),('d',323,'Mac and cheese'),('d',753,'Mac and cheese'),('d',762,'Mac and cheese'),('d',921,'Mac and cheese'),('d',418,'Crispy / smashed potatoes'),('d',432,'Crispy / smashed potatoes'),('d',945,'Other'),('d',1057,'Chicken tenders / popcorn chicken'),('d',193,'Cheese (other)'),
# Desserts
('p',304,'French toast / brioche'),('p',427,'Chocolate cake / fudge cake'),('p',755,'Custard tart / pastel de nata'),
('p',286,'Croissants / pastries / cinnamon buns'),('p',1067,'Croissants / pastries / cinnamon buns'),('p',1098,'Ice cream (other)'),('p',1159,'Ice cream (other)'),('p',1163,'Chocolate mousse / pot'),
('p',239,'Chocolate (other)'),('p',1212,'Chocolate (other)'),('p',585,'Gelato'),('p',1208,'Fruit / berries'),
('p',210,'Tart (other)'),('p',859,'Tart (other)'),('p',244,'Tart (other)'),
('p',272,'Ice cream (other)'),('p',348,'Sticky toffee pudding'),('p',806,'Victoria sponge / sponge cake'),('p',996,'Jelly / custard / childhood puddings'),
('p',297,'Chocolate (other)'),('p',1049,'Other'),('p',680,'Ice cream (other)'),
('p',180,'Churros'),('p',884,'Ice cream (other)'),('p',888,'Brownie'),('p',1007,'Chocolate cake / fudge cake'),
('p',1217,'Fruit / berries'),('p',421,'Banoffee pie'),
('p',451,'Bingsu / Asian desserts'),('p',746,'Bingsu / Asian desserts'),('p',990,'Bingsu / Asian desserts'),('p',1172,'Mochi'),
('p',331,'Drink instead of dessert'),('p',792,'Tiramisu'),('p',1019,'Ice cream (other)'),('p',1278,'Jelly / custard / childhood puddings'),
]
# Category rule changes
MERGE = {('s','Empanadas'): 'Empanadas / arepas / Latin bites',
         ('s','Skewers / satay / yakitori'): 'Chicken satay / skewers',
         ('d','Tenderstem / broccoli'): 'Creamed spinach / greens',
         # 26 Nov 2026, Gordon: one Steak dish for every cut; the cut split is kept as 'cuts' in the main-course trend
         ('m','Fillet steak'): 'Steak (unspecified cut)',
         ('m','Ribeye steak'): 'Steak (unspecified cut)',
         ('m','Sirloin / striploin'): 'Steak (unspecified cut)',
         ('m','Tomahawk'): 'Steak (unspecified cut)',
         ('m','Chateaubriand / cote de boeuf / T-bone'): 'Steak (unspecified cut)',
         ('m','Wagyu'): 'Steak (unspecified cut)',
         ('m','Bavette / flat iron / hanger / picanha'): 'Steak (unspecified cut)',
         ('m','Steak frites / steak and chips'): 'Steak (unspecified cut)',
}
NEW = {'Vegetable starters (other)': ['Other vegetable starters', 'Vegetables and salad'],
       'Thai dishes (other)': ['Other Thai dishes', 'Asian']}
LABEL = {'Steak (unspecified cut)': 'Steak',
         'Chicken satay / skewers': 'Skewers, satay and yakitori',
         'Ramen / pho / noodle soup': 'Ramen, pho and Asian soups',
         'Fried chicken / tenders / karaage': 'Fried chicken and tenders',
         'Bavette / flat iron / hanger / picanha': 'Bavette, rump and other steak cuts',
         'Tagine / Middle Eastern': 'Tagine, Middle Eastern and Greek',
         'Seafood platter': 'Seafood platters and stews',
         'Chicken tenders / popcorn chicken': 'Chicken tenders and bites',
         'Fried fish / whitebait / seafood': 'Fried fish and other seafood',
         'Padron peppers': 'Padron and other peppers',
         'Pakora / bhaji': 'Pakora, bhaji and samosa',
         'Sausage / pigs in blankets': 'Sausage, bacon and pigs in blankets',
         'Greek / tomato salad': 'Tomatoes and Greek salad',
         'Victoria sponge / sponge cake': 'Sponge and other cakes',
         'Bingsu / Asian desserts': 'Bingsu and other Asian desserts',
         'Meringue': 'Other meringue desserts',
         'Caramel / toffee dessert': 'Other caramel and toffee desserts',
         'Clootie dumpling / Scottish puddings': 'Clootie dumpling and Scottish puddings'}
GROUP = {'French onion soup': 'Soup', 'Mac and cheese': 'Pasta and Italian', 'Rice dishes (other)': 'Rice and grains',
         'Rice (other)': 'Rice and grains', 'Patatas bravas': 'Potatoes and fries', 'Halloumi': 'Cheese',
         'Burrata': 'Cheese', 'Burrata / stracciatella': 'Cheese', 'Mozzarella sticks / fried cheese': 'Cheese',
         'Sweets / sweeties': 'Other answers'}

STEAK_CUTS = ['Fillet steak', 'Ribeye steak', 'Sirloin / striploin', 'Tomahawk', 'Chateaubriand / cote de boeuf / T-bone', 'Wagyu', 'Bavette / flat iron / hanger / picanha', 'Steak frites / steak and chips']

# ---- 26 Nov 2026, second audit (Gordon: fix, splitting large groups where it means something) ----
# Families: variants of one dish become one dish; the split is kept as 'parts' on the trend (shown on the dish page).
FAMILY = {
 'm': {'Margherita pizza': 'Pizza (other)', 'Pepperoni / diavola pizza': 'Pizza (other)',
       'Smash burger': 'Burger (other)',
       'Chicken tikka masala': 'Curry (other)', 'Butter chicken': 'Curry (other)', 'Lamb curry (rogan josh, karahi)': 'Curry (other)',
       'Rack of lamb / lamb chops': 'Lamb (other)', 'Lamb shoulder / leg / rump': 'Lamb (other)', 'Lamb shank': 'Lamb (other)',
       'Peking / crispy duck': 'Duck'},
 # one Chips and fries dish with every kind inside it, opened as a sub layer (Gordon, 26 Nov 2026: group, don't split)
 'd': {'Chunky / triple-cooked chips': 'Skinny / French fries', 'Truffle fries': 'Skinny / French fries', 'Loaded / dirty fries': 'Skinny / French fries',
       'Sweet potato fries': 'Skinny / French fries'},
 # ice cream, gelato and sorbet are one frozen dessert; cheesecake and the meringue desserts fold together
 'p': {'Basque cheesecake': 'Baked / New York cheesecake', 'Gelato': 'Ice cream (other)', 'Soft serve / Mr Whippy': 'Ice cream (other)', 'Sorbet': 'Ice cream (other)',
       'Sundae / knickerbocker glory': 'Ice cream (other)', 'Pavlova': 'Meringue', 'Eton mess': 'Meringue'},
 's': {'Chicken liver pate / parfait': 'Pate / terrine / foie gras'},
}
DRINK_FAMILY = {
 'k': {'Diet Coke / Coke Zero': 'Coca-Cola', 'Latte / flat white / cappuccino': 'Coffee (other)', 'Iced coffee / iced latte': 'Coffee (other)'},
 'a': {'Spicy margarita': 'Margarita (classic / frozen)', 'Beer (other)': 'Lager / pilsner'},
}
LABEL2 = {
 'Pizza (other)': 'Pizza', 'Burger (other)': 'Burger', 'Curry (other)': 'Curry', 'Lamb (other)': 'Lamb',
 'Skinny / French fries': 'Chips and fries', 'Fried potatoes / chips': 'Chips and fries',
 'Baked / New York cheesecake': 'Cheesecake', 'Ice cream (other)': 'Ice cream, gelato and sorbet', 'Meringue': 'Pavlova and meringue',
 'Pate / terrine / foie gras': 'Pâté and parfait',
 'Coca-Cola': 'Coke and Diet Coke', 'Coffee (other)': 'Coffee', 'Margarita (classic / frozen)': 'Margarita', 'Lager / pilsner': 'Lager and beer',
 'Cocktail (other / named house cocktail)': 'House and other cocktails',
 # one name for one dish across courses
 'Hummus / dips / falafel': 'Hummus and dips', 'Dumplings / gyoza / wontons': 'Dumplings and dim sum',
 'Fried chicken / tenders / karaage': 'Fried chicken and tenders', 'Fried chicken': 'Fried chicken and tenders',
 'Chicken tenders / popcorn chicken': 'Fried chicken and tenders', 'Sushi': 'Sushi and sashimi',
 # plain names instead of bracketed lists
 'Game (venison, pigeon, quail, duck)': 'Game', 'Meat on the side (steak, venison, bone marrow)': 'Meat on the side',
 'Sauces (peppercorn, bearnaise)': 'Steak sauces', 'Pasta starter (cacio e pepe, small pasta)': 'Pasta starters',
 'Thai curry (green, red, massaman)': 'Thai curry', 'Salt and chilli (chicken, squid)': 'Salt and chilli', 'Korean (bibimbap, bulgogi, KFC)': 'Korean',
 'Game birds (pigeon, grouse, pheasant)': 'Game birds', 'Beans (baked, refried, pinto)': 'Beans', 'Charcuterie (Parma ham, jamon)': 'Charcuterie',
 'Dal (black dal, tadka)': 'Dal', 'French bistro classics (cassoulet, coq au vin)': 'French bistro classics', 'Fried pickles (frickles)': 'Fried pickles',
}
# Counted in the course base and in groups, but not ranked as a dish and given no dish page: leftovers and non-dishes
EXCLUDE = {'Pasta (other)', 'Potatoes (other)', 'Chocolate (other)', 'Soup (other)', 'Cheese (other)', 'Fish (other)', 'Pork (other)',
           'Chicken (other)', 'Beef (other)', 'Chinese dishes (other)', 'Noodles (other)', 'Vegetable starters (other)', 'Thai dishes (other)',
           'Salad (other)', 'Eggs (other)', 'Rice (other)', 'Rice dishes (other)', 'Cauliflower (other)', 'Pudding (other)', 'Tart (other)',
           'Drink instead of dessert', 'No dessert / not a dessert person', 'Savoury instead of dessert',
           'Tasting menu', 'Tapas / small plates selection', 'Tapas / small plates'}
GROUP2 = {'Drink instead of dessert': 'Other answers', 'No dessert / not a dessert person': 'Other answers', 'Savoury instead of dessert': 'Other answers',
          'Tasting menu': 'Other answers', 'Tapas / small plates selection': 'Other answers', 'Tapas / small plates': 'Other answers',
          'Pate / terrine / foie gras': 'Pâté and charcuterie', 'Charcuterie / antipasti board': 'Pâté and charcuterie', 'Charcuterie (Parma ham, jamon)': 'Pâté and charcuterie',
          'Eggs (other)': 'Brunch, sandwiches and eggs', 'Breakfast / brunch': 'Brunch, sandwiches and eggs', 'Sandwich / toastie': 'Brunch, sandwiches and eggs'}

# ---- 4 Dec 2026, third audit (Gordon: "check across all categories", after spotting that ramen and noodles had no place) ----
# Rule 1: one dish in different versions (sauce, shape, broth, base) is one dish, like steak, pizza and curry already are.
# Rule 2: guests who answer at the ingredient level ("any potatoes", "anything chocolate") get their own row instead of being dropped.
# Other catch-alls (other pork, fish, chicken, beef, Chinese, cheese, tart) mix different dishes, so they stay unranked.
R += [
 # noodle dishes coded to the meat or to Japanese: the answer names one noodle dish
 ('m',28,'Noodles (other)'),('m',85,'Noodles (other)'),('m',217,'Noodles (other)'),('m',289,'Noodles (other)'),('m',503,'Noodles (other)'),
 ('m',850,'Noodles (other)'),('m',410,'Chow mein / fried noodles'),
 ('m',148,'Ramen'),('m',785,'Ramen'),('m',867,'Ramen'),('m',1095,'Ramen'),
 # pasta dishes coded to the meat, fish or veg: the answer names one pasta dish first
 ('m',20,'Pasta (other)'),('m',656,'Pasta (other)'),('m',680,'Pasta (other)'),('m',894,'Pasta (other)'),
 ('m',1094,'Amatriciana / arrabbiata / tomato pasta'),('m',67,'Ravioli / filled pasta'),
 ('m',118,'Lasagne'),('m',686,'Lasagne'),('m',1200,'Lasagne'),('m',1159,'Ragu / bolognese'),
 ('m',238,'Seafood pasta'),('m',353,'Seafood pasta'),('m',371,'Seafood pasta'),('m',611,'Seafood pasta'),
 # named potato dishes left in "other potatoes"
 ('d',317,'Dauphinoise / gratin'),('d',574,'Mash / pomme puree'),('d',1246,'Salt and chilli (chicken, squid)'),
]
_PASTA = ['Lasagne', 'Ragu / bolognese', 'Carbonara', 'Ravioli / filled pasta', 'Pesto pasta', 'Gnocchi', 'Truffle pasta', 'Cacio e pepe',
          'Amatriciana / arrabbiata / tomato pasta', 'Seafood pasta']
_NOODLES = ['Ramen', 'Pho / Vietnamese', 'Pad thai', 'Laksa', 'Dan dan / Sichuan noodles', 'Chow mein / fried noodles']
_SOUP = ['French onion soup', 'Lentil / pea / veg soup', 'Tomato soup', 'Seafood soup / chowder / bisque', 'Cullen skink', 'Ramen / pho / noodle soup']
FAMILY['m'].update({c: 'Pasta (other)' for c in _PASTA})
FAMILY['m'].update({c: 'Noodles (other)' for c in _NOODLES})
FAMILY['s'].update({c: 'Soup (other)' for c in _SOUP})
LABEL2.update({'Pasta (other)': 'Pasta', 'Noodles (other)': 'Noodles and ramen', 'Soup (other)': 'Soup',
               'Potatoes (other)': 'Potatoes, any style', 'Chocolate (other)': 'Chocolate, any style',
               'Aperol spritz': 'Spritz', 'Champagne': 'Champagne and fizz'})
PARTL3 = {'Pasta (other)': 'Pasta, kind not named', 'Noodles (other)': 'Other noodles', 'Soup (other)': 'Other soups', 'Pho / Vietnamese': 'Pho',
          'Ramen / pho / noodle soup': 'Ramen and Asian noodle soups', 'Hugo / limoncello / other spritz': 'Hugo and other spritzes',
          'Prosecco / cava / sparkling': 'Prosecco, cava and sparkling', "Tommy's margarita": "Tommy's margarita"}
EXCLUDE -= {'Pasta (other)', 'Noodles (other)', 'Soup (other)', 'Potatoes (other)', 'Chocolate (other)'}
GROUP.update({'Pasta (other)': 'Pasta and Italian', 'Noodles (other)': 'Asian', 'Soup (other)': 'Soup', 'Potatoes (other)': 'Potatoes and fries',
              'Chocolate (other)': 'Chocolate desserts'})
DRINK_FAMILY['a'].update({"Tommy's margarita": 'Margarita (classic / frozen)', 'Hugo / limoncello / other spritz': 'Aperol spritz',
                          'Prosecco / cava / sparkling': 'Champagne'})

# ---- 8 Dec 2026: Seafood split into three groups (Gordon: "a clearer split where appropriate, granularity but clarity") ----
SHELL, FISH, MIXED = 'Shellfish and squid', 'Fish', 'Seafood platters and mixed'
COMBINED = 'Fish and shellfish (all)'   # only where respondent rows are needed to split (segments, course pairings)
SEAFOOD_SPLIT = {c: SHELL for c in (
    'Scallops', 'Prawns / langoustines', 'Langoustines / prawns', 'Oysters', 'Mussels / clams', 'Mussels', 'Crab', 'Lobster',
    'Crab / lobster', 'Prawn cocktail', 'Prawn toast / sesame toast', 'Squid / calamari / octopus', 'Calamari / squid')}
SEAFOOD_SPLIT.update({c: FISH for c in (
    'Cod / hake / white fish', 'Salmon', 'Smoked salmon / cured fish', 'Tuna / swordfish', 'Sushi', 'Sushi / sashimi',
    'Sushi / sashimi / ceviche', 'Ceviche / crudo / raw fish', 'Caviar', 'Fish and chips', 'Fish cakes / fish fritters',
    'Fried fish / whitebait / seafood', 'Fish (other)', 'Cullen skink')})
SEAFOOD_SPLIT.update({c: MIXED for c in (
    'Seafood platter', 'Surf and turf', 'Paella', 'Seafood pasta', 'Seafood soup / chowder / bisque')})
GROUP2.update(SEAFOOD_SPLIT)
