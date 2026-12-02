------- The funnel as a whole, stage by stage, with the drop at each step
DROP VIEW IF EXISTS q1_funnel;
CREATE VIEW q1_funnel AS
WITH t AS (
    SELECT COUNT(*)      AS leads,
           SUM(contacted) AS contacted,
           SUM(triaged)   AS triaged,
           SUM(booked)    AS booked,
           SUM(attended)  AS attended,
           SUM(paid)      AS paid
    FROM leads
)
SELECT 'Lead created' AS stage, leads AS reached,
       100.0                                  AS pct_of_leads, NULL AS pct_of_previous FROM t
UNION ALL SELECT 'Contacted',  contacted, ROUND(100.0 * contacted / leads, 1),
                                          ROUND(100.0 * contacted / leads, 1) FROM t
UNION ALL SELECT 'Triaged',    triaged,   ROUND(100.0 * triaged   / leads, 1),
                                          ROUND(100.0 * triaged   / contacted, 1) FROM t
UNION ALL SELECT 'Booked',     booked,    ROUND(100.0 * booked    / leads, 1),
                                          ROUND(100.0 * booked    / triaged, 1) FROM t
UNION ALL SELECT 'Attended',   attended,  ROUND(100.0 * attended  / leads, 1),
                                          ROUND(100.0 * attended  / booked, 1) FROM t
UNION ALL SELECT 'Paid',       paid,      ROUND(100.0 * paid      / leads, 1),
                                          ROUND(100.0 * paid      / attended, 1) FROM t;


------- How much of the funnel can be attributed to a channel at all, which bounds every channel conclusion drawn from it
DROP VIEW IF EXISTS q2_attribution_coverage;
CREATE VIEW q2_attribution_coverage AS
SELECT CASE WHEN recorded_lead_source = '' THEN 'No source recorded'
            ELSE 'Source recorded' END                                   AS attribution,
       COUNT(*)                                                          AS leads,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM leads), 1)         AS pct_of_leads,
       SUM(paid)                                                         AS paid,
       ROUND(100.0 * SUM(paid) / (SELECT SUM(paid) FROM leads), 1)        AS pct_of_paid
FROM leads
GROUP BY attribution
ORDER BY leads DESC;


------- The channel league table as reported, built on what the CRM wrote down
DROP VIEW IF EXISTS q3_as_reported;
CREATE VIEW q3_as_reported AS
SELECT CASE WHEN recorded_lead_source = '' THEN '(not recorded)'
            ELSE recorded_lead_source END        AS reported_source,
       COUNT(*)                                  AS leads,
       SUM(paid)                                 AS paid,
       ROUND(100.0 * SUM(paid) / COUNT(*), 2)    AS lead_to_paid_pct
FROM leads
GROUP BY reported_source
ORDER BY lead_to_paid_pct DESC;


------- The same league table on the true channel, which is what the reported one is trying and failing to show
DROP VIEW IF EXISTS q4_actual;
CREATE VIEW q4_actual AS
SELECT true_channel,
       COUNT(*)                                  AS leads,
       SUM(paid)                                 AS paid,
       ROUND(100.0 * SUM(paid) / COUNT(*), 2)    AS lead_to_paid_pct
FROM leads
GROUP BY true_channel
ORDER BY lead_to_paid_pct DESC;


------- What each reported value is really made of, which is where the mis-ranking comes from
DROP VIEW IF EXISTS q5_composition;
CREATE VIEW q5_composition AS
SELECT CASE WHEN recorded_lead_source = '' THEN '(not recorded)'
            ELSE recorded_lead_source END                    AS reported_source,
       true_channel,
       COUNT(*)                                              AS leads,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (
             PARTITION BY CASE WHEN recorded_lead_source = '' THEN '(not recorded)'
                               ELSE recorded_lead_source END), 1)
                                                             AS pct_of_reported_source
FROM leads
GROUP BY reported_source, true_channel
HAVING leads > 0
ORDER BY reported_source, leads DESC;


------- Volume understated and conversion misread, per true channel, as a single summary of the damage
DROP VIEW IF EXISTS q6_damage;
CREATE VIEW q6_damage AS
WITH reported_for_true AS (
    -- the conversion rate a reader would attribute to this traffic, by looking
    -- up whatever value the CRM recorded against it
    SELECT l.true_channel,
           COUNT(*)                                           AS true_leads,
           SUM(l.paid)                                        AS true_paid,
           AVG(r.lead_to_paid_pct)                            AS implied_pct
    FROM leads l
    JOIN q3_as_reported r
      ON r.reported_source = CASE WHEN l.recorded_lead_source = ''
                                  THEN '(not recorded)' ELSE l.recorded_lead_source END
    GROUP BY l.true_channel
)
SELECT t.true_channel,
       t.true_leads,
       ROUND(100.0 * t.true_paid / t.true_leads, 2)           AS actual_pct,
       ROUND(t.implied_pct, 2)                                AS reported_as_pct,
       ROUND(100.0 * t.true_paid / t.true_leads - t.implied_pct, 2)
                                                              AS pct_points_out
FROM reported_for_true t
ORDER BY ABS(100.0 * t.true_paid / t.true_leads - t.implied_pct) DESC;
