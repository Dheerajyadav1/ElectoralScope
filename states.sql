SELECT state, COUNT(*) AS seats, ROUND(100.0*SUM(voters)/SUM(electors),2) AS pooled_turnout,
       ROUND(AVG(gap),2) AS mean_margin_pp, COUNT(change) AS matched,
       ROUND(AVG(change),2) AS mean_turnout_change_pp
FROM seats GROUP BY state ORDER BY pooled_turnout DESC;
