state = fields.Selection([
    ('under_construction', 'Under Construction'),
    ('constructed', 'Constructed'),
    ('reserved', 'Reserved'),
], default='under_construction')
