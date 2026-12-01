
-- ============================================
-- HEAD INJURY RESEARCH PLATFORM
-- MODULE: TESTING LIBRARY
-- ============================================

CREATE SCHEMA IF NOT EXISTS testlibrary;

-- 1. TEST CATEGORIES
-- CREATE TABLE testlibrary.test_categories (
--     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
--     name VARCHAR(150) NOT NULL,
--     slug VARCHAR(150) NOT NULL UNIQUE,
--     description TEXT,
--     status VARCHAR(20) NOT NULL DEFAULT 'active'
--         CHECK (status IN ('active', 'inactive')),
--     created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
--     updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
-- );

-- 2. INDIVIDUAL TESTS
CREATE TABLE testlibrary.tests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    category_id UUID NOT NULL
        REFERENCES testlibrary.test_categories(id),
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    clinical_purpose TEXT,
    testing_method TEXT,
    intended_use TEXT,
    evidence_status VARCHAR(30) NOT NULL DEFAULT 'not_reviewed'
        CHECK (evidence_status IN (
            'not_reviewed',
            'under_review',
            'clinician_reviewed',
            'protocol_approved'
        )),
    status VARCHAR(20) NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'active', 'retired')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. MEASUREMENT DEFINITIONS
CREATE TABLE testlibrary.measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    data_type VARCHAR(30) NOT NULL
        CHECK (data_type IN (
            'numeric',
            'categorical',
            'waveform',
            'event',
            'derived'
        )),
    canonical_unit VARCHAR(50),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. TEST-TO-MEASUREMENT RELATIONSHIPS
CREATE TABLE testlibrary.test_measurements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    test_id UUID NOT NULL
        REFERENCES testlibrary.tests(id) ON DELETE CASCADE,
    measurement_id UUID NOT NULL
        REFERENCES testlibrary.measurements(id),
    requirement_level VARCHAR(20) NOT NULL DEFAULT 'required'
        CHECK (requirement_level IN (
            'required',
            'recommended',
            'optional'
        )),
    measurement_role VARCHAR(20) NOT NULL DEFAULT 'primary'
        CHECK (measurement_role IN (
            'primary',
            'secondary'
        )),
    notes TEXT,
    UNIQUE (test_id, measurement_id),
    UNIQUE (id, test_id)
);

-- 5. TECHNICAL TEST REQUIREMENTS
CREATE TABLE testlibrary.test_requirements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    test_id UUID NOT NULL
        REFERENCES testlibrary.tests(id) ON DELETE CASCADE,

    test_measurement_id UUID,

    parameter_key VARCHAR(150) NOT NULL,
    parameter_label VARCHAR(200) NOT NULL,

    value_type VARCHAR(20) NOT NULL
        CHECK (value_type IN ('numeric', 'text', 'boolean')),

    operator VARCHAR(20) NOT NULL
        CHECK (operator IN (
            'min',
            'max',
            'equals',
            'range',
            'contains'
        )),

    numeric_value NUMERIC,
    min_numeric_value NUMERIC,
    max_numeric_value NUMERIC,
    text_value TEXT,
    boolean_value BOOLEAN,

    unit VARCHAR(50),

    importance VARCHAR(20) NOT NULL DEFAULT 'required'
        CHECK (importance IN (
            'required',
            'preferred',
            'optional'
        )),

    rationale TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    FOREIGN KEY (test_measurement_id, test_id)
        REFERENCES testlibrary.test_measurements(id, test_id),

    CHECK (
        (value_type = 'numeric'
            AND (
                (operator = 'range'
                    AND numeric_value IS NULL
                    AND min_numeric_value IS NOT NULL
                    AND max_numeric_value IS NOT NULL
                    AND min_numeric_value <= max_numeric_value)
                OR
                (operator IN ('min', 'max', 'equals')
                    AND numeric_value IS NOT NULL
                    AND min_numeric_value IS NULL
                    AND max_numeric_value IS NULL)
            )
            AND text_value IS NULL
            AND boolean_value IS NULL
        )
        OR
        (value_type = 'text'
            AND operator IN ('equals', 'contains')
            AND numeric_value IS NULL
            AND min_numeric_value IS NULL
            AND max_numeric_value IS NULL
            AND text_value IS NOT NULL
            AND boolean_value IS NULL
        )
        OR
        (value_type = 'boolean'
            AND operator = 'equals'
            AND numeric_value IS NULL
            AND min_numeric_value IS NULL
            AND max_numeric_value IS NULL
            AND text_value IS NULL
            AND boolean_value IS NOT NULL
        )
    )
);

-- INDEXES
CREATE INDEX idx_tests_category
    ON testlibrary.tests(category_id);

CREATE INDEX idx_test_measurements_test
    ON testlibrary.test_measurements(test_id);

CREATE INDEX idx_test_measurements_measurement
    ON testlibrary.test_measurements(measurement_id);

CREATE INDEX idx_requirements_test
    ON testlibrary.test_requirements(test_id);

-- INITIAL CATEGORY DATA
INSERT INTO testlibrary.test_categories
    (name, slug, description)
VALUES
    ('HRV and autonomic nervous system',
     'hrv-autonomic',
     'Heart rate variability and autonomic function assessment'),

    ('EEG and neurofeedback',
     'eeg-neurofeedback',
     'Brain electrical activity and neurofeedback'),

    ('EMG biofeedback',
     'emg-biofeedback',
     'Muscle electrical activity and biofeedback'),

    ('Vestibular and balance',
     'vestibular-balance',
     'Vestibular function and postural balance'),

    ('Gait and movement',
     'gait-movement',
     'Gait, coordination and movement analysis'),

    ('Cognitive testing',
     'cognitive-testing',
     'Memory, attention and cognitive performance'),

    ('Respiratory biofeedback',
     'respiratory-biofeedback',
     'Respiratory activity and breathing biofeedback')

ON CONFLICT (slug) DO NOTHING;


INSERT INTO testlibrary.tests
(category_id, name, slug, description, clinical_purpose, testing_method, intended_use)

SELECT
    c.id,
    t.name,
    t.slug,
    t.description,
    t.purpose,
    t.method,
    t.intended_use
FROM (
    VALUES

    ('hrv-autonomic', 'Resting HRV Assessment',
     'resting-hrv',
     'Measures heart rate variability at rest.',
     'Assess autonomic regulation.',
     'ECG or validated PPG',
     'clinical_research'),

    ('hrv-autonomic', 'Paced Breathing HRV',
     'paced-breathing-hrv',
     'Measures HRV during controlled breathing.',
     'Evaluate respiratory-linked autonomic responses.',
     'ECG or validated PPG with respiration',
     'clinical_research'),

    ('hrv-autonomic', 'Autonomic Response Assessment',
     'autonomic-response',
     'Measures physiological responses to a defined stimulus.',
     'Study autonomic response and recovery.',
     'ECG or PPG with documented protocol',
     'research'),

    ('eeg-neurofeedback', 'Resting-State EEG',
     'resting-state-eeg',
     'Records spontaneous electrical brain activity.',
     'Assess resting EEG characteristics.',
     'Multichannel EEG',
     'clinical_research'),

    ('eeg-neurofeedback', 'Quantitative EEG',
     'quantitative-eeg',
     'Analyzes EEG frequency and spectral characteristics.',
     'Study EEG signal patterns.',
     'EEG with validated signal analysis',
     'research'),

    ('eeg-neurofeedback', 'EEG Neurofeedback',
     'eeg-neurofeedback',
     'Provides feedback based on recorded EEG activity.',
     'Support neurofeedback training.',
     'EEG and feedback software',
     'rehabilitation_research'),

    ('emg-biofeedback', 'Surface EMG Assessment',
     'surface-emg',
     'Records electrical activity of skeletal muscles.',
     'Evaluate muscle activation.',
     'Surface EMG electrodes',
     'clinical_research'),

    ('emg-biofeedback', 'Muscle Relaxation Biofeedback',
     'muscle-relaxation',
     'Measures muscle activity during relaxation training.',
     'Monitor muscle tension and relaxation.',
     'Surface EMG',
     'rehabilitation'),

    ('vestibular-balance', 'Postural Stability Assessment',
     'postural-stability',
     'Measures postural sway during standing.',
     'Assess balance performance.',
     'Force plate or validated motion sensors',
     'clinical_research'),

    ('vestibular-balance', 'Sensory Organization Assessment',
     'sensory-organization',
     'Examines balance under varying sensory conditions.',
     'Study sensory contributions to postural control.',
     'Validated dynamic posturography',
     'clinical_research'),

    ('vestibular-balance', 'Vestibulo-Ocular Assessment',
     'vestibulo-ocular',
     'Measures eye movements during vestibular testing.',
     'Evaluate vestibulo-ocular function.',
     'Video-oculography or appropriate eye tracking',
     'clinical_research'),

    ('gait-movement', 'Walking Gait Analysis',
     'walking-gait',
     'Measures walking characteristics.',
     'Assess gait performance.',
     'Motion capture or instrumented walkway',
     'clinical_research'),

    ('gait-movement', 'Gait Symmetry Assessment',
     'gait-symmetry',
     'Compares left and right gait characteristics.',
     'Evaluate gait asymmetry.',
     'Bilateral movement or pressure sensors',
     'research'),

    ('gait-movement', 'Dynamic Balance Assessment',
     'dynamic-balance',
     'Measures stability during movement.',
     'Evaluate dynamic postural control.',
     'Motion sensors or force platform',
     'clinical_research'),

    ('cognitive-testing', 'Attention Assessment',
     'attention-assessment',
     'Measures sustained and selective attention.',
     'Evaluate attentional performance.',
     'Validated computerized cognitive testing',
     'clinical_research'),

    ('cognitive-testing', 'Working Memory Assessment',
     'working-memory',
     'Measures short-term information processing.',
     'Evaluate working memory performance.',
     'Validated cognitive testing software',
     'clinical_research'),

    ('cognitive-testing', 'Processing Speed Assessment',
     'processing-speed',
     'Measures speed of cognitive responses.',
     'Evaluate processing speed.',
     'Computerized reaction-time testing',
     'clinical_research'),

    ('respiratory-biofeedback', 'Breathing Assessment',
     'breathing-assessment',
     'Measures respiratory rate and breathing patterns.',
     'Evaluate respiratory patterns.',
     'Respiratory belt or validated respiratory sensor',
     'clinical_research'),

    ('respiratory-biofeedback', 'Respiratory Biofeedback',
     'respiratory-biofeedback',
     'Provides feedback on breathing patterns.',
     'Support respiratory training.',
     'Respiratory sensor and feedback software',
     'rehabilitation'),

    ('respiratory-biofeedback', 'Diaphragmatic Breathing Assessment',
     'diaphragmatic-breathing',
     'Evaluates breathing movement and respiratory excursion.',
     'Study breathing mechanics.',
     'Respiratory movement sensors',
     'research'),

    ('respiratory-biofeedback', 'Respiratory-HRV Coherence',
     'respiratory-hrv-coherence',
     'Examines relationships between respiration and heart rate variability.',
     'Study cardiorespiratory coupling.',
     'Synchronized ECG or PPG and respiration',
     'research')

) AS t(
    category_slug,
    name,
    slug,
    description,
    purpose,
    method,
    intended_use
)
JOIN testlibrary.test_categories c
    ON c.slug = t.category_slug

ON CONFLICT (slug) DO NOTHING;


INSERT INTO testlibrary.measurements
    (name, slug, description, data_type, canonical_unit)
VALUES

-- HRV and autonomic nervous system
('Heart Rate', 'heart-rate', 'Average or instantaneous heart rate.', 'numeric', 'bpm'),
('RR Interval', 'rr-interval', 'Time between consecutive R-wave peaks.', 'numeric', 'ms'),
('NN Interval', 'nn-interval', 'Normal-to-normal interval after artifact and ectopic-beat handling.', 'numeric', 'ms'),
('RMSSD', 'rmssd', 'Root mean square of successive differences in NN intervals.', 'numeric', 'ms'),
('SDNN', 'sdnn', 'Standard deviation of NN intervals.', 'numeric', 'ms'),
('LF Power', 'lf-power', 'Low-frequency HRV spectral power; interpretation depends on recording and analysis method.', 'numeric', 'ms²'),
('HF Power', 'hf-power', 'High-frequency HRV spectral power.', 'numeric', 'ms²'),
('Autonomic Recovery Time', 'autonomic-recovery-time', 'Time required for a measured autonomic response to return toward baseline.', 'derived', 's'),

-- EEG and neurofeedback
('EEG Signal', 'eeg-waveform', 'Raw electrical brain activity recorded by EEG electrodes.', 'waveform', 'µV'),
('EEG Band Power', 'eeg-band-power', 'Calculated EEG power within a specified frequency band.', 'derived', 'µV²'),
('EEG Coherence', 'eeg-coherence', 'Frequency-specific connectivity measure between EEG channels.', 'derived', 'dimensionless'),
('EEG Event Marker', 'eeg-event-marker', 'Timestamp or event marker associated with EEG recording.', 'event', 'timestamp'),

-- EMG biofeedback
('EMG Signal', 'emg-waveform', 'Raw electrical muscle activity.', 'waveform', 'µV'),
('EMG RMS Amplitude', 'emg-rms', 'Root mean square amplitude of the EMG signal.', 'derived', 'µV'),
('EMG Activation Duration', 'emg-activation-duration', 'Duration of a detected muscle activation.', 'numeric', 'ms'),
('Resting EMG Activity', 'emg-resting-activity', 'Measured muscle activity during a resting period.', 'numeric', 'µV'),

-- Vestibular and balance
('Center of Pressure Position', 'cop-position', 'Center of pressure position along a recorded axis.', 'numeric', 'mm'),
('Sway Path Length', 'sway-path', 'Total distance traveled by the center of pressure during a balance trial.', 'numeric', 'mm'),
('Sway Velocity', 'sway-velocity', 'Average or calculated center of pressure movement velocity.', 'numeric', 'mm/s'),
('Sway Area', 'sway-area', 'Area covered by center of pressure movement.', 'numeric', 'mm²'),
('Head Angular Velocity', 'head-angular-velocity', 'Angular velocity of head movement.', 'numeric', 'deg/s'),
('Eye Angular Velocity', 'eye-angular-velocity', 'Angular velocity of eye movement.', 'numeric', 'deg/s'),
('Vestibulo-Ocular Reflex Gain', 'vor-gain', 'Ratio of eye velocity to head velocity under a defined testing protocol.', 'derived', 'dimensionless'),
('Corrective Saccade', 'corrective-saccade', 'Detected corrective eye movement during vestibular testing.', 'event', 'event'),

-- Gait and movement
('Gait Speed', 'gait-speed', 'Walking speed during a defined gait trial.', 'numeric', 'm/s'),
('Cadence', 'cadence', 'Number of steps taken per minute.', 'numeric', 'steps/min'),
('Step Length', 'step-length', 'Distance between successive foot contacts of opposite feet.', 'numeric', 'm'),
('Stride Length', 'stride-length', 'Distance covered during one complete gait cycle.', 'numeric', 'm'),
('Stance Time', 'stance-time', 'Time a foot remains in contact with the ground.', 'numeric', 's'),
('Swing Time', 'swing-time', 'Time a foot is not in contact with the ground.', 'numeric', 's'),
('Gait Symmetry Index', 'gait-symmetry-index', 'Calculated comparison of left and right gait characteristics; formula must be recorded.', 'derived', '%'),
('Joint Angle', 'joint-angle', 'Measured or calculated angle of a joint during movement.', 'numeric', 'degrees'),
('Linear Acceleration', 'linear-acceleration', 'Linear acceleration measured during movement.', 'numeric', 'm/s²'),
('Angular Velocity', 'angular-velocity', 'Rotational velocity measured during movement.', 'numeric', 'deg/s'),

-- Cognitive testing
('Cognitive Accuracy', 'cognitive-accuracy', 'Percentage of correctly completed responses.', 'numeric', '%'),
('Reaction Time', 'reaction-time', 'Time between stimulus presentation and response.', 'numeric', 'ms'),
('Omission Errors', 'omission-errors', 'Number of required responses that were not made.', 'numeric', 'count'),
('Commission Errors', 'commission-errors', 'Number of incorrect or inappropriate responses.', 'numeric', 'count'),
('Recall Score', 'recall-score', 'Score obtained on a defined memory or recall task.', 'numeric', 'points'),

-- Respiratory biofeedback
('Respiration Rate', 'respiration-rate', 'Number of respiratory cycles per minute.', 'numeric', 'breaths/min'),
('Respiratory Signal', 'respiratory-waveform', 'Raw respiratory waveform recorded by a respiratory sensor.', 'waveform', 'device-dependent'),
('Tidal Volume', 'tidal-volume', 'Volume of air inhaled or exhaled during a normal breath.', 'numeric', 'mL'),
('Inspiratory Duration', 'inspiratory-duration', 'Duration of the inspiratory phase.', 'numeric', 's'),
('Expiratory Duration', 'expiratory-duration', 'Duration of the expiratory phase.', 'numeric', 's'),
('Respiratory Excursion', 'respiratory-excursion', 'Measured movement or expansion associated with breathing.', 'numeric', 'mm'),
('Respiratory-HRV Coherence', 'respiratory-hrv-coherence', 'Calculated relationship between respiratory rhythm and heart-rate variability using a defined method.', 'derived', 'dimensionless')

ON CONFLICT (slug) DO NOTHING;


WITH mapping(test_slug, measurement_slug, requirement_level, measurement_role, notes) AS (
    VALUES

    -- HRV
    ('resting-hrv', 'heart-rate', 'required', 'primary', 'Record resting heart rate.'),
    ('resting-hrv', 'nn-interval', 'recommended', 'primary', 'Use for HRV calculations when available.'),
    ('resting-hrv', 'rmssd', 'recommended', 'primary', 'Time-domain HRV measure.'),
    ('resting-hrv', 'sdnn', 'recommended', 'secondary', 'Record with the measurement duration.'),
    ('resting-hrv', 'lf-power', 'optional', 'secondary', 'Frequency-domain measure; document analysis method.'),
    ('resting-hrv', 'hf-power', 'optional', 'secondary', 'Frequency-domain measure; document analysis method.'),

    ('paced-breathing-hrv', 'heart-rate', 'required', 'primary', 'Record heart-rate response.'),
    ('paced-breathing-hrv', 'nn-interval', 'recommended', 'primary', 'Used for HRV calculations.'),
    ('paced-breathing-hrv', 'rmssd', 'recommended', 'primary', 'Measure HRV during paced breathing.'),
    ('paced-breathing-hrv', 'respiration-rate', 'required', 'secondary', 'Record actual breathing rate.'),
    ('paced-breathing-hrv', 'respiratory-waveform', 'recommended', 'secondary', 'Capture breathing pattern when available.'),
    ('paced-breathing-hrv', 'respiratory-hrv-coherence', 'optional', 'secondary', 'Requires a defined coherence calculation.'),

    ('autonomic-response', 'heart-rate', 'required', 'primary', 'Record response to the defined challenge.'),
    ('autonomic-response', 'nn-interval', 'recommended', 'primary', 'Support HRV analysis.'),
    ('autonomic-response', 'rmssd', 'recommended', 'secondary', 'Compare baseline and response periods.'),
    ('autonomic-response', 'autonomic-recovery-time', 'recommended', 'secondary', 'Calculate recovery using a defined endpoint.'),

    -- EEG
    ('resting-state-eeg', 'eeg-waveform', 'required', 'primary', 'Raw EEG recording.'),
    ('resting-state-eeg', 'eeg-event-marker', 'recommended', 'secondary', 'Record task and condition markers.'),
    ('resting-state-eeg', 'eeg-band-power', 'recommended', 'secondary', 'Calculated using documented processing settings.'),

    ('quantitative-eeg', 'eeg-waveform', 'required', 'primary', 'Raw EEG is required for independent processing.'),
    ('quantitative-eeg', 'eeg-band-power', 'required', 'primary', 'Document frequency bands and calculation method.'),
    ('quantitative-eeg', 'eeg-coherence', 'optional', 'secondary', 'Document reference, montage and calculation method.'),
    ('quantitative-eeg', 'eeg-event-marker', 'recommended', 'secondary', 'Identify recording conditions and events.'),

    ('eeg-neurofeedback', 'eeg-waveform', 'required', 'primary', 'Record EEG signal used by the feedback system.'),
    ('eeg-neurofeedback', 'eeg-band-power', 'required', 'primary', 'Record the feedback target and calculated band power.'),
    ('eeg-neurofeedback', 'eeg-event-marker', 'recommended', 'secondary', 'Record session and training events.'),

    -- EMG
    ('surface-emg', 'emg-waveform', 'required', 'primary', 'Raw surface EMG recording.'),
    ('surface-emg', 'emg-rms', 'recommended', 'secondary', 'Calculated amplitude measure.'),
    ('surface-emg', 'emg-activation-duration', 'optional', 'secondary', 'Record activation timing when available.'),
    ('surface-emg', 'emg-resting-activity', 'recommended', 'secondary', 'Record baseline muscle activity.'),

    ('muscle-relaxation', 'emg-waveform', 'required', 'primary', 'Capture muscle activity during training.'),
    ('muscle-relaxation', 'emg-rms', 'required', 'primary', 'Track muscle activity during feedback.'),
    ('muscle-relaxation', 'emg-resting-activity', 'recommended', 'secondary', 'Compare baseline and post-training activity.'),

    -- Vestibular and balance
    ('postural-stability', 'cop-position', 'recommended', 'primary', 'Record center of pressure in available axes.'),
    ('postural-stability', 'sway-path', 'recommended', 'primary', 'Calculate total sway path.'),
    ('postural-stability', 'sway-velocity', 'recommended', 'secondary', 'Calculate sway velocity.'),
    ('postural-stability', 'sway-area', 'recommended', 'secondary', 'Document area calculation method.'),

    ('sensory-organization', 'cop-position', 'recommended', 'primary', 'Record center of pressure across test conditions.'),
    ('sensory-organization', 'sway-path', 'recommended', 'secondary', 'Calculate sway path for each condition.'),
    ('sensory-organization', 'sway-velocity', 'recommended', 'secondary', 'Calculate sway velocity for each condition.'),

    ('vestibulo-ocular', 'head-angular-velocity', 'recommended', 'primary', 'Record head movement velocity.'),
    ('vestibulo-ocular', 'eye-angular-velocity', 'recommended', 'primary', 'Record eye movement velocity.'),
    ('vestibulo-ocular', 'vor-gain', 'recommended', 'secondary', 'Calculate using a documented protocol.'),
    ('vestibulo-ocular', 'corrective-saccade', 'recommended', 'secondary', 'Record detected corrective saccades.'),

    -- Gait and movement
    ('walking-gait', 'gait-speed', 'recommended', 'primary', 'Measure walking speed.'),
    ('walking-gait', 'cadence', 'recommended', 'secondary', 'Measure steps per minute.'),
    ('walking-gait', 'step-length', 'recommended', 'secondary', 'Measure step length.'),
    ('walking-gait', 'stride-length', 'recommended', 'secondary', 'Measure stride length.'),
    ('walking-gait', 'stance-time', 'recommended', 'secondary', 'Measure stance phase duration.'),
    ('walking-gait', 'swing-time', 'recommended', 'secondary', 'Measure swing phase duration.'),

    ('gait-symmetry', 'step-length', 'recommended', 'primary', 'Compare left and right step lengths.'),
    ('gait-symmetry', 'stance-time', 'recommended', 'secondary', 'Compare left and right stance times.'),
    ('gait-symmetry', 'swing-time', 'recommended', 'secondary', 'Compare left and right swing times.'),
    ('gait-symmetry', 'gait-symmetry-index', 'recommended', 'primary', 'Document the exact formula used.'),

    ('dynamic-balance', 'gait-speed', 'recommended', 'secondary', 'Record movement speed where applicable.'),
    ('dynamic-balance', 'linear-acceleration', 'recommended', 'primary', 'Capture movement acceleration.'),
    ('dynamic-balance', 'angular-velocity', 'recommended', 'secondary', 'Capture rotational movement.'),
    ('dynamic-balance', 'joint-angle', 'optional', 'secondary', 'Record joint kinematics when available.'),

    -- Cognitive
    ('attention-assessment', 'cognitive-accuracy', 'recommended', 'primary', 'Record correct response percentage.'),
    ('attention-assessment', 'reaction-time', 'recommended', 'primary', 'Record response latency.'),
    ('attention-assessment', 'omission-errors', 'recommended', 'secondary', 'Count missed target responses.'),
    ('attention-assessment', 'commission-errors', 'recommended', 'secondary', 'Count incorrect responses.'),

    ('working-memory', 'cognitive-accuracy', 'recommended', 'primary', 'Record task accuracy.'),
    ('working-memory', 'reaction-time', 'recommended', 'secondary', 'Record response latency.'),
    ('working-memory', 'recall-score', 'recommended', 'primary', 'Record task-specific recall score.'),

    ('processing-speed', 'reaction-time', 'recommended', 'primary', 'Record response latency.'),
    ('processing-speed', 'cognitive-accuracy', 'recommended', 'secondary', 'Interpret speed alongside accuracy.'),

    -- Respiratory
    ('breathing-assessment', 'respiration-rate', 'recommended', 'primary', 'Measure breathing rate.'),
    ('breathing-assessment', 'respiratory-waveform', 'recommended', 'primary', 'Capture respiratory pattern.'),
    ('breathing-assessment', 'tidal-volume', 'optional', 'secondary', 'Only when supported by appropriate measurement equipment.'),
    ('breathing-assessment', 'inspiratory-duration', 'optional', 'secondary', 'Measure inspiratory phase.'),
    ('breathing-assessment', 'expiratory-duration', 'optional', 'secondary', 'Measure expiratory phase.'),

    ('respiratory-biofeedback', 'respiration-rate', 'required', 'primary', 'Track breathing rate during feedback.'),
    ('respiratory-biofeedback', 'respiratory-waveform', 'recommended', 'primary', 'Capture breathing pattern.'),
    ('respiratory-biofeedback', 'respiratory-excursion', 'optional', 'secondary', 'Use when the sensor supports excursion measurement.'),

    ('diaphragmatic-breathing', 'respiration-rate', 'recommended', 'primary', 'Track breathing rate.'),
    ('diaphragmatic-breathing', 'respiratory-waveform', 'recommended', 'primary', 'Capture breathing pattern.'),
    ('diaphragmatic-breathing', 'respiratory-excursion', 'recommended', 'secondary', 'Measure respiratory movement when supported.'),

    ('respiratory-hrv-coherence', 'heart-rate', 'recommended', 'secondary', 'Record heart-rate response.'),
    ('respiratory-hrv-coherence', 'nn-interval', 'recommended', 'primary', 'Use for HRV calculation.'),
    ('respiratory-hrv-coherence', 'respiration-rate', 'required', 'primary', 'Record respiratory rhythm.'),
    ('respiratory-hrv-coherence', 'respiratory-waveform', 'recommended', 'secondary', 'Capture respiratory signal.'),
    ('respiratory-hrv-coherence', 'respiratory-hrv-coherence', 'recommended', 'primary', 'Record calculated coherence using a documented method.')
)
INSERT INTO testlibrary.test_measurements
    (test_id, measurement_id, requirement_level, measurement_role, notes)
SELECT
    t.id,
    m.id,
    mapping.requirement_level,
    mapping.measurement_role,
    mapping.notes
FROM mapping
JOIN testlibrary.tests t
    ON t.slug = mapping.test_slug
JOIN testlibrary.measurements m
    ON m.slug = mapping.measurement_slug
ON CONFLICT (test_id, measurement_id) DO NOTHING;