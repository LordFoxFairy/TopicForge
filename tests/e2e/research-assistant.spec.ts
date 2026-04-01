import { expect, test } from "@playwright/test";

test("research assistant renders a recommendation in mock mode", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "Research Topic Assistant" })).toBeVisible();

  await page.getByLabel("Research brief").fill(
    "I want a feasible AI4Healthcare topic for low-resource screening clinics."
  );
  await page.getByRole("button", { name: "Generate Recommendation" }).click();

  await expect(page.getByText("Recommendation ready. Keep refining in the same session.")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Candidate Directions" })).toBeVisible();
  await expect(page.locator("#recommended-direction")).toHaveText("Edge-ready screening workflow");
  await expect(
    page.getByRole("heading", { name: "Edge-ready screening workflow" }).first()
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "Mock clinical imaging study" })).toBeVisible();
});
