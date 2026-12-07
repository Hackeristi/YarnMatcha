INSERT INTO yarn_weight (id, name, meters_from, meters_to) VALUES
    (0, 'lace',        600, NULL),
    (1, 'super fine',  400, 600),
    (2, 'fine',        260, 400),
    (3, 'light',       210, 260),
    (4, 'medium',      130, 210),
    (5, 'bulky',        90, 130),
    (6, 'super bulky',  40,  90),
    (7, 'jumbo',         0,  40);

INSERT INTO technique (id, name) VALUES
    (1, 'knitting'),
    (2, 'crochet');

INSERT INTO technique_weight (id_weight, id_technique, mm_from, mm_to) VALUES
    (0, 1,  1.5,  2.25), (0, 2,  1.5,  2.25),
    (1, 1,  2.25, 3.25), (1, 2,  2.25, 3.5),
    (2, 1,  3.25, 3.75), (2, 2,  3.5,  4.5),
    (3, 1,  3.75, 4.5),  (3, 2,  4.5,  5.5),
    (4, 1,  4.5,  5.5),  (4, 2,  5.5,  6.5),
    (5, 1,  5.5,  8),    (5, 2,  6.5,  9),
    (6, 1,  8,   12.75), (6, 2,  9,   15),
    (7, 1, 12.75, NULL), (7, 2, 15,   NULL);

INSERT INTO season (id, name) VALUES
    (1, 'spring'),
    (2, 'summer'),
    (3, 'autumn'),
    (4, 'winter');

INSERT INTO fiber (id, name, vegan, sensitive_skin) VALUES
    (1,  'wool',         0, 0),
    (2,  'merino wool',  0, 1),
    (3,  'alpaca',       0, 0),
    (4,  'mohair',       0, 0),
    (5,  'silk',         0, 1),
    (6,  'cashmere',     0, 1),
    (7,  'cotton',       1, 1),
    (8,  'linen',        1, 1),
    (9,  'viscose',      1, 1),
    (10, 'bamboo',       1, 1),
    (11, 'acrylic',      1, 1),
    (12, 'polyester',    1, 1),
    (13, 'nylon',        1, 1),
    (14, 'yak',          0, 1);

INSERT INTO season_fiber (id_season, id_fiber) VALUES
    -- spring
    (1, 2), (1, 5), (1, 7), (1, 9), (1, 10), (1, 11), (1, 12), (1, 13), (1,14),
    -- summer
    (2, 5), (2, 7), (2, 8), (2, 9), (2, 10), (2, 12), (2, 13),
    -- autumn
    (3, 1), (3, 2), (3, 3), (3, 6), (3, 7), (3, 11), (3, 12), (3, 13), (3,14),
    -- winter
    (4, 1), (4, 2), (4, 3), (4, 4), (4, 6), (4, 11), (4, 12), (4, 13),(4,14);

INSERT INTO project_type (id, name) VALUES
    (1, 'sweater'),
    (2, 'blouse'),
    (3, 'top'),
    (4, 'socks'),
    (5, 'hat'),
    (6, 'scarf'),
    (7, 'gloves'),
    (8,  'cardigan'),
    (9,  'skirt'),
    (10, 'dress'),
    (11, 'blanket'),
    (12, 'shawl'),
    (13, 'bag'),
    (14, 'poncho'),
    (15, 'vest'),
    (16, 'headband'),
    (17, 'shorts'),
    (18, 'slippers'),
    (19, 'leg_warmers'),
    (20, 'cushion_cover'),
    (21, 'table_runner'),
    (22, 'beach_cover_up');

INSERT INTO skill_level (id, level) VALUES
    (1, 'beginner'),
    (2, 'intermediate'),
    (3, 'advanced');
