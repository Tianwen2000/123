// 文件说明：提供 fallback meta 前端静态数据或映射配置。
import rawCategories from "../../../backend/app/configs/categories.json";
import rawTools from "../../../backend/app/configs/tools.json";

function sortByOrder(items) {
  return [...items].sort((left, right) => (right.sort_order || 0) - (left.sort_order || 0));
}

export const fallbackCategories = sortByOrder(rawCategories).filter((item) => item.enabled !== false);

const fallbackToolOrder = {
  dev: ["byte-converter"],
};

function sortFallbackTools(items) {
  return [...items].sort((left, right) => {
    if (left.category !== right.category) {
      return 0;
    }
    const order = fallbackToolOrder[left.category] || [];
    const leftIndex = order.indexOf(left.slug);
    const rightIndex = order.indexOf(right.slug);
    if (leftIndex === -1 && rightIndex === -1) {
      return 0;
    }
    if (leftIndex === -1) {
      return 1;
    }
    if (rightIndex === -1) {
      return -1;
    }
    return leftIndex - rightIndex;
  });
}

export const fallbackTools = sortFallbackTools(rawTools.filter((item) => item.enabled !== false && item.visible !== false));

export function getFallbackTool(slug) {
  return rawTools.find((tool) => tool.enabled !== false && tool.slug === slug) || null;
}
