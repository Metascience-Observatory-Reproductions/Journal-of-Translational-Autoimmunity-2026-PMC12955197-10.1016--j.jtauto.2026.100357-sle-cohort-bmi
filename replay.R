# Regenerate the BMI_kg_m2 column of mmc2.xlsx (sheet DataEntry) in base R and compare.
# Writes compare_R.csv; exits non-zero unless all 90 values equal round(generated, 1).
d <- read.csv("PMC12955197-sle-cohort-data.csv", check.names = FALSE, encoding = "UTF-8",
              stringsAsFactors = FALSE)
set.seed(2026)
bmi_hc  <- rnorm(30, mean = 22.5, sd = 2.2)   # rows 1-30   (Group = 0)
bmi_sle <- rnorm(60, mean = 24.0, sd = 4.8)   # rows 31-90  (Group = 1)
gen <- c(bmi_hc, bmi_sle)
pub <- d$BMI_kg_m2
ok <- abs(pub - gen) <= 0.05 + 1e-9 & round(gen, 1) == pub
cmp <- data.frame(sheet_row = seq_along(pub) + 1, Patient_ID = d$Patient_ID,
                  BMI_kg_m2_published = pub,
                  BMI_kg_m2_generated = formatC(gen, digits = 17, format = "g"),
                  BMI_kg_m2_diff = sprintf("%.2e", pub - gen))
write.csv(cmp, "compare_R.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat(sprintf("HC: %d of 30 BMI values reproduced in R\n", sum(ok[1:30])))
cat(sprintf("SLE: %d of 60 BMI values reproduced in R\n", sum(ok[31:90])))
cat(sprintf("\n%d of 90 BMI values reproduced in R.\n", sum(ok)))
quit(status = if (all(ok)) 0 else 1)
