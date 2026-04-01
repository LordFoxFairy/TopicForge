import { expect, test } from "@playwright/test";

test("research assistant renders a recommendation in mock mode", async ({ page }) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "科研选题助手" })).toBeVisible();

  await page.getByLabel("研究 brief").fill(
    "我想做一个适合低资源基层筛查场景的 AI 医疗方向，请优先考虑可行性。"
  );
  await page.getByRole("button", { name: "生成选题建议" }).click();

  await expect(
    page.getByText("建议已生成。你可以直接继续追问，让系统沿当前会话继续收敛。")
  ).toBeVisible();
  await expect(page.getByRole("heading", { name: "可选研究路线比较" })).toBeVisible();
  await expect(page.locator("#recommended-direction")).toHaveText("面向低资源筛查的轻量化工作流");
  await expect(
    page.getByRole("heading", { name: "面向低资源筛查的轻量化工作流" }).first()
  ).toBeVisible();
  await expect(page.getByRole("link", { name: "示例临床筛查研究" })).toBeVisible();
});
