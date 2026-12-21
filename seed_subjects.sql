INSERT INTO subjects (name)
VALUES
    ('Mathematics'),
    ('Physics'),
    ('Chemistry'),
    ('Biology'),
    ('Physical Education'),
    ('English'),
    ('Computer Education'),
    ('Arts'),
ON CONFLICT(name) DO NOTHING;