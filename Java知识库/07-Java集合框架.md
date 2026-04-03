# Java集合框架详解

## 目录
1. [集合框架概览](#集合框架概览)
2. [List集合详解](#list集合详解)
3. [Set集合详解](#set集合详解)
4. [Map集合详解](#map集合详解)
5. [集合工具类](#集合工具类)
6. [性能对比与选择](#性能对比与选择)
7. [常见问题与最佳实践](#常见问题与最佳实践)

---

## 集合框架概览

### 1.1 集合框架的"家谱图"

想象Java集合框架就像一个"数据容器超市"，不同的容器适合存放不同类型的数据：

```
Collection (接口)
    ├── List (接口) - 有序可重复，像排队
    │   ├── ArrayList - 数组实现，查询快
    │   ├── LinkedList - 链表实现，增删快
    │   └── Vector - 线程安全的ArrayList（老旧）
    │
    ├── Set (接口) - 无序不可重复，像去重后的花名册
    │   ├── HashSet - 哈希表实现，查询最快
    │   ├── LinkedHashSet - 保持插入顺序
    │   └── TreeSet - 自动排序
    │
    └── Queue (接口) - 队列，FIFO
        ├── LinkedList - 双端队列
        └── PriorityQueue - 优先级队列

Map (接口) - 键值对，像字典
    ├── HashMap - 哈希表实现
    ├── LinkedHashMap - 保持插入顺序
    ├── TreeMap - 自动排序
    └── Hashtable - 线程安全（老旧）
```

### 1.2 核心区别对比表

| 集合类型 | 是否有序 | 是否可重复 | 是否线程安全 | 时间复杂度 | 使用场景 |
|---------|---------|-----------|------------|----------|---------|
| ArrayList | 是 | 是 | 否 | 查询O(1) | 频繁查询，少量增删 |
| LinkedList | 是 | 是 | 否 | 增删O(1) | 频繁增删 |
| HashSet | 否 | 否 | 否 | O(1) | 快速查找，去重 |
| LinkedHashSet | 是 | 否 | 否 | O(1) | 需要保持插入顺序的去重场景 |
| TreeSet | 是（排序） | 否 | 否 | O(log n) | 需要排序的场景 |
| HashMap | 否 | - | 否 | O(1) | 键值对存储，快速查找 |
| LinkedHashMap | 是 | - | 否 | O(1) | 需要保持插入顺序的键值对 |
| TreeMap | 是（排序） | - | 否 | O(log n) | 需要按键排序的键值对 |

---

## List集合详解

### 2.1 ArrayList - "动态数组"

**比喻**：就像一个可伸缩的柜子，每个格子都有编号，查找快但增删需要移动其他物品。

#### 核心特性
- 底层使用**数组**实现
- 查询速度快：O(1)
- 增删效率低：需要移动元素，平均O(n)
- 初始容量10，扩容时1.5倍增长
- 非线程安全

#### 代码示例

```java
import java.util.*;

public class ArrayListDemo {
    public static void main(String[] args) {
        // 1. 基本创建与操作
        List<String> fruits = new ArrayList<>();
        fruits.add("苹果");
        fruits.add("香蕉");
        fruits.add("橙子");
        System.out.println("水果列表: " + fruits);

        // 2. 指定位置插入
        fruits.add(1, "葡萄");  // 在索引1处插入
        System.out.println("插入后: " + fruits);

        // 3. 根据索引获取元素（快速）
        String first = fruits.get(0);
        System.out.println("第一个水果: " + first);

        // 4. 根据索引删除
        fruits.remove(2);
        System.out.println("删除索引2后: " + fruits);

        // 5. 根据内容删除
        fruits.remove("香蕉");
        System.out.println("删除香蕉后: " + fruits);

        // 6. 遍历方式
        System.out.println("\n=== 遍历方式 ===");

        // 方式1：普通for循环（可以操作索引）
        System.out.println("for循环:");
        for (int i = 0; i < fruits.size(); i++) {
            System.out.println("索引" + i + ": " + fruits.get(i));
        }

        // 方式2：增强for循环（最常用）
        System.out.println("\n增强for循环:");
        for (String fruit : fruits) {
            System.out.println(fruit);
        }

        // 方式3：Iterator（可以在遍历时删除）
        System.out.println("\nIterator遍历:");
        Iterator<String> iterator = fruits.iterator();
        while (iterator.hasNext()) {
            String fruit = iterator.next();
            if (fruit.equals("苹果")) {
                iterator.remove();  // 安全删除
            }
        }

        // 7. 转数组
        String[] fruitArray = fruits.toArray(new String[0]);

        // 8. 判断操作
        System.out.println("\n是否包含橙子: " + fruits.contains("橙子"));
        System.out.println("列表是否为空: " + fruits.isEmpty());
        System.out.println("列表大小: " + fruits.size());
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：存储商品列表（电商系统）
 */
public class ProductListDemo {
    static class Product {
        private Long id;
        private String name;
        private BigDecimal price;

        // 构造器、getter、setter省略
    }

    public List<Product> getProductsByCategory(Long categoryId) {
        // 模拟从数据库查询商品列表
        List<Product> products = new ArrayList<>();

        // 适合场景：数据量不大，需要频繁按索引访问
        products.add(new Product(1L, "iPhone", new BigDecimal("5999")));
        products.add(new Product(2L, "iPad", new BigDecimal("3299")));
        products.add(new Product(3L, "MacBook", new BigDecimal("12999")));

        return products;
    }

    // 分页查询
    public List<Product> getPage(List<Product> allProducts, int page, int pageSize) {
        int start = (page - 1) * pageSize;
        int end = Math.min(start + pageSize, allProducts.size());

        // ArrayList支持高效的子列表操作
        return allProducts.subList(start, end);
    }
}

/**
 * 场景2：批量处理数据
 */
public class BatchProcessDemo {
    public void processBatch(List<String> dataList) {
        int batchSize = 1000;
        List<List<String>> batches = new ArrayList<>();

        // 分批处理
        for (int i = 0; i < dataList.size(); i += batchSize) {
            int end = Math.min(i + batchSize, dataList.size());
            batches.add(dataList.subList(i, end));
        }

        // 处理每一批
        for (List<String> batch : batches) {
            processBatchData(batch);
        }
    }

    private void processBatchData(List<String> batch) {
        // 批量处理逻辑
    }
}
```

### 2.2 LinkedList - "双向链表"

**比喻**：就像一列火车，每节车厢只知道前一节和后一节，增删方便但需要从头找位置。

#### 核心特性
- 底层使用**双向链表**实现
- 增删速度快：O(1)，不需要移动元素
- 查询效率低：需要遍历，平均O(n)
- 实现了Queue接口，可作为队列使用
- 非线程安全

#### 代码示例

```java
import java.util.*;

public class LinkedListDemo {
    public static void main(String[] args) {
        // 1. 创建与基本操作
        LinkedList<String> tasks = new LinkedList<>();
        tasks.add("任务1");
        tasks.add("任务2");
        tasks.add("任务3");
        System.out.println("任务列表: " + tasks);

        // 2. 链表特有操作
        tasks.addFirst("紧急任务");  // 在头部添加
        tasks.addLast("收尾任务");    // 在尾部添加
        System.out.println("添加首尾后: " + tasks);

        // 3. 获取首尾元素
        String firstTask = tasks.getFirst();
        String lastTask = tasks.getLast();
        System.out.println("首个任务: " + firstTask);
        System.out.println("最后任务: " + lastTask);

        // 4. 删除首尾元素
        String removedFirst = tasks.removeFirst();
        String removedLast = tasks.removeLast();
        System.out.println("删除的首个任务: " + removedFirst);
        System.out.println("删除的最后任务: " + removedLast);

        // 5. 作为队列使用（FIFO）
        System.out.println("\n=== 队列操作 ===");
        Queue<String> queue = new LinkedList<>();
        queue.offer("客户1");  // 入队
        queue.offer("客户2");
        queue.offer("客户3");

        while (!queue.isEmpty()) {
            String customer = queue.poll();  // 出队
            System.out.println("正在服务: " + customer);
        }

        // 6. 作为双端队列使用
        System.out.println("\n=== 双端队列操作 ===");
        Deque<String> deque = new LinkedList<>();
        deque.addFirst("前端");    // 从前端添加
        deque.addLast("后端");     // 从后端添加
        deque.addFirst("UI");      // 从前端添加

        System.out.println("双端队列: " + deque);
        System.out.println("从前端获取: " + deque.pollFirst());
        System.out.println("从后端获取: " + deque.pollLast());

        // 7. 作为栈使用（LIFO）
        System.out.println("\n=== 栈操作 ===");
        Deque<String> stack = new LinkedList<>();
        stack.push("页面1");    // 压栈
        stack.push("页面2");
        stack.push("页面3");

        while (!stack.isEmpty()) {
            String page = stack.pop();  // 出栈
            System.out.println("后退到: " + page);
        }
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：实现浏览器历史记录（双端队列）
 */
public class BrowserHistory {
    private final Deque<String> history = new LinkedList<>();
    private final Deque<String> forwardStack = new LinkedList<>();
    private static final int MAX_HISTORY = 50;

    public void visit(String url) {
        history.push(url);
        forwardStack.clear();  // 清空前进栈

        // 限制历史记录大小
        if (history.size() > MAX_HISTORY) {
            history.removeLast();
        }
    }

    public String goBack() {
        if (history.isEmpty()) return null;

        String current = history.pop();
        forwardStack.push(current);

        return history.isEmpty() ? null : history.peek();
    }

    public String goForward() {
        if (forwardStack.isEmpty()) return null;

        String url = forwardStack.pop();
        history.push(url);
        return url;
    }
}

/**
 * 场景2：实现简单的消息队列
 */
public class SimpleMessageQueue {
    private final LinkedList<String> queue = new LinkedList<>();
    private final int maxSize;

    public SimpleMessageQueue(int maxSize) {
        this.maxSize = maxSize;
    }

    // 生产者：添加消息
    public synchronized boolean produce(String message) {
        if (queue.size() >= maxSize) {
            return false;  // 队列已满
        }
        queue.offer(message);
        return true;
    }

    // 消费者：消费消息
    public synchronized String consume() {
        return queue.poll();
    }

    public int size() {
        return queue.size();
    }
}

/**
 * 场景3：实现LRU缓存（最近最少使用）
 */
public class LRUCache<K, V> {
    private final int capacity;
    private final Map<K, V> cache = new HashMap<>();
    private final Deque<K> accessOrder = new LinkedList<>();

    public LRUCache(int capacity) {
        this.capacity = capacity;
    }

    public void put(K key, V value) {
        // 如果key已存在，先移除旧位置
        if (cache.containsKey(key)) {
            accessOrder.remove(key);
        }

        // 如果容量已满，移除最久未使用的
        if (cache.size() >= capacity) {
            K lruKey = accessOrder.removeLast();
            cache.remove(lruKey);
        }

        // 添加新元素
        cache.put(key, value);
        accessOrder.addFirst(key);
    }

    public V get(K key) {
        if (!cache.containsKey(key)) {
            return null;
        }

        // 更新访问顺序
        accessOrder.remove(key);
        accessOrder.addFirst(key);

        return cache.get(key);
    }
}
```

### 2.3 ArrayList vs LinkedList 对比

```java
/**
 * 性能对比测试
 */
public class ListPerformanceTest {
    private static final int SIZE = 100000;

    public static void main(String[] args) {
        List<Integer> arrayList = new ArrayList<>();
        List<Integer> linkedList = new LinkedList<>();

        // 填充数据
        for (int i = 0; i < SIZE; i++) {
            arrayList.add(i);
            linkedList.add(i);
        }

        // 测试随机访问
        System.out.println("=== 随机访问测试 ===");
        testRandomAccess(arrayList, "ArrayList");
        testRandomAccess(linkedList, "LinkedList");

        // 测试头部插入
        System.out.println("\n=== 头部插入测试 ===");
        testInsertAtBeginning(new ArrayList<>(), "ArrayList");
        testInsertAtBeginning(new LinkedList<>(), "LinkedList");

        // 测试尾部插入
        System.out.println("\n=== 尾部插入测试 ===");
        testInsertAtEnd(new ArrayList<>(), "ArrayList");
        testInsertAtEnd(new LinkedList<>(), "LinkedList");

        // 测试中间删除
        System.out.println("\n=== 中间删除测试 ===");
        testRemoveFromMiddle(new ArrayList<>(arrayList), "ArrayList");
        testRemoveFromMiddle(new LinkedList<>(linkedList), "LinkedList");
    }

    private static void testRandomAccess(List<Integer> list, String name) {
        long start = System.currentTimeMillis();
        for (int i = 0; i < 10000; i++) {
            int index = (int) (Math.random() * SIZE);
            list.get(index);
        }
        long end = System.currentTimeMillis();
        System.out.println(name + " 随机访问耗时: " + (end - start) + "ms");
    }

    private static void testInsertAtBeginning(List<Integer> list, String name) {
        long start = System.currentTimeMillis();
        for (int i = 0; i < 10000; i++) {
            list.add(0, i);
        }
        long end = System.currentTimeMillis();
        System.out.println(name + " 头部插入耗时: " + (end - start) + "ms");
    }

    private static void testInsertAtEnd(List<Integer> list, String name) {
        long start = System.currentTimeMillis();
        for (int i = 0; i < 10000; i++) {
            list.add(i);
        }
        long end = System.currentTimeMillis();
        System.out.println(name + " 尾部插入耗时: " + (end - start) + "ms");
    }

    private static void testRemoveFromMiddle(List<Integer> list, String name) {
        long start = System.currentTimeMillis();
        for (int i = 0; i < 5000; i++) {
            list.remove(list.size() / 2);
        }
        long end = System.currentTimeMillis();
        System.out.println(name + " 中间删除耗时: " + (end - start) + "ms");
    }
}
```

---

## Set集合详解

### 3.1 HashSet - "哈希集合"

**比喻**：就像一个带编号的储物柜系统，通过哈希算法快速找到位置，不保证顺序。

#### 核心特性
- 底层使用**HashMap**实现
- 元素唯一，自动去重
- 查询、插入、删除都是O(1)
- 不保证顺序
- 允许一个null元素
- 非线程安全

#### 代码示例

```java
import java.util.*;

public class HashSetDemo {
    public static void main(String[] args) {
        // 1. 基本操作
        Set<String> names = new HashSet<>();
        names.add("张三");
        names.add("李四");
        names.add("王五");
        names.add("张三");  // 重复元素不会被添加
        System.out.println("姓名集合: " + names);
        System.out.println("集合大小: " + names.size());  // 3

        // 2. 判断操作
        System.out.println("是否包含张三: " + names.contains("张三"));
        System.out.println("是否包含赵六: " + names.contains("赵六"));

        // 3. 删除操作
        names.remove("李四");
        System.out.println("删除李四后: " + names);

        // 4. 集合运算
        Set<String> set1 = new HashSet<>(Arrays.asList("A", "B", "C"));
        Set<String> set2 = new HashSet<>(Arrays.asList("B", "C", "D"));

        // 并集
        Set<String> union = new HashSet<>(set1);
        union.addAll(set2);
        System.out.println("并集: " + union);

        // 交集
        Set<String> intersection = new HashSet<>(set1);
        intersection.retainAll(set2);
        System.out.println("交集: " + intersection);

        // 差集
        Set<String> difference = new HashSet<>(set1);
        difference.removeAll(set2);
        System.out.println("差集: " + difference);

        // 5. 自定义对象去重
        Set<Student> students = new HashSet<>();
        students.add(new Student(1, "张三"));
        students.add(new Student(2, "李四"));
        students.add(new Student(1, "张三"));  // 不会重复添加

        System.out.println("\n学生数量: " + students.size());  // 2
    }
}

// 必须正确实现hashCode()和equals()
class Student {
    private int id;
    private String name;

    public Student(int id, String name) {
        this.id = id;
        this.name = name;
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Student student = (Student) o;
        return id == student.id && Objects.equals(name, student.name);
    }

    @Override
    public int hashCode() {
        return Objects.hash(id, name);
    }

    @Override
    public String toString() {
        return "Student{id=" + id + ", name='" + name + "'}";
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：数据去重
 */
public class DataDeduplication {
    // 去除重复的用户ID
    public static Set<Long> removeDuplicateIds(List<Long> userIds) {
        return new HashSet<>(userIds);
    }

    // 批量插入数据库前去重
    public void batchInsertUsers(List<User> users) {
        // 使用Set去重
        Set<User> uniqueUsers = new HashSet<>(users);

        // 批量插入
        List<User> userList = new ArrayList<>(uniqueUsers);
        userRepository.saveAll(userList);
    }
}

/**
 * 场景2：权限系统
 */
public class PermissionSystem {
    // 用户的权限集合
    private Map<Long, Set<String>> userPermissions = new HashMap<>();

    public void grantPermission(Long userId, String permission) {
        userPermissions
            .computeIfAbsent(userId, k -> new HashSet<>())
            .add(permission);
    }

    public boolean hasPermission(Long userId, String permission) {
        Set<String> permissions = userPermissions.get(userId);
        return permissions != null && permissions.contains(permission);
    }

    public void revokePermission(Long userId, String permission) {
        Set<String> permissions = userPermissions.get(userId);
        if (permissions != null) {
            permissions.remove(permission);
        }
    }

    // 检查是否拥有所有指定权限
    public boolean hasAllPermissions(Long userId, Set<String> requiredPermissions) {
        Set<String> userPerms = userPermissions.get(userId);
        return userPerms != null && userPerms.containsAll(requiredPermissions);
    }
}

/**
 * 场景3：黑名单/白名单
 */
public class BlackWhiteList {
    private final Set<String> blacklist = new HashSet<>();
    private final Set<String> whitelist = new HashSet<>();

    public void addToBlacklist(String item) {
        blacklist.add(item);
    }

    public boolean isBlacklisted(String item) {
        return blacklist.contains(item);
    }

    public void addToWhitelist(String item) {
        whitelist.add(item);
    }

    public boolean isWhitelisted(String item) {
        return whitelist.contains(item);
    }

    // 检查是否允许访问
    public boolean isAllowed(String item) {
        // 白名单优先
        if (whitelist.contains(item)) {
            return true;
        }
        // 黑名单检查
        if (blacklist.contains(item)) {
            return false;
        }
        // 默认策略
        return true;
    }
}
```

### 3.2 LinkedHashSet - "有序的哈希集合"

**比喻**：就像一个带编号的储物柜系统，但还记录了存放的先后顺序。

#### 核心特性
- 继承自HashSet
- 使用链表维护插入顺序
- 性能略低于HashSet
- 仍然保证O(1)的查询性能

#### 代码示例

```java
import java.util.*;

public class LinkedHashSetDemo {
    public static void main(String[] args) {
        // 1. 基本使用
        Set<String> orderedNames = new LinkedHashSet<>();
        orderedNames.add("张三");
        orderedNames.add("李四");
        orderedNames.add("王五");
        orderedNames.add("张三");  // 重复

        System.out.println("保持插入顺序: " + orderedNames);
        // 输出: [张三, 李四, 王五]

        // 2. 对比HashSet
        Set<String> hashSet = new HashSet<>();
        hashSet.add("A");
        hashSet.add("B");
        hashSet.add("C");
        hashSet.add("D");
        hashSet.add("E");

        Set<String> linkedHashSet = new LinkedHashSet<>();
        linkedHashSet.add("A");
        linkedHashSet.add("B");
        linkedHashSet.add("C");
        linkedHashSet.add("D");
        linkedHashSet.add("E");

        System.out.println("\nHashSet顺序: " + hashSet);
        System.out.println("LinkedHashSet顺序: " + linkedHashSet);

        // 3. 实际应用：去重但保持顺序
        List<String> originalList = Arrays.asList(
            "苹果", "香蕉", "苹果", "橙子", "香蕉", "葡萄"
        );

        // 去重并保持原始顺序
        List<String> uniqueList = new ArrayList<>(
            new LinkedHashSet<>(originalList)
        );

        System.out.println("\n原始列表: " + originalList);
        System.out.println("去重后: " + uniqueList);
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：保持顺序的数据去重
 */
public class OrderedDataProcessor {
    public List<String> processLogs(List<String> logLines) {
        // 去除重复日志行，但保持首次出现的顺序
        return new ArrayList<>(new LinkedHashSet<>(logLines));
    }

    public List<String> getUniqueCategories(List<Product> products) {
        // 获取所有不重复的分类，并保持出现的顺序
        Set<String> categories = new LinkedHashSet<>();
        for (Product product : products) {
            categories.add(product.getCategory());
        }
        return new ArrayList<>(categories);
    }
}

/**
 * 场景2：最近访问记录（去重+保序）
 */
public class RecentAccessTracker {
    private final LinkedHashSet<String> recentItems = new LinkedHashSet<>();
    private final int maxSize;

    public RecentAccessTracker(int maxSize) {
        this.maxSize = maxSize;
    }

    public void access(String item) {
        // 先移除（如果存在）
        recentItems.remove(item);

        // 添加到末尾
        recentItems.add(item);

        // 如果超过大小限制，移除最旧的
        if (recentItems.size() > maxSize) {
            Iterator<String> iterator = recentItems.iterator();
            iterator.next();
            iterator.remove();
        }
    }

    public List<String> getRecentItems() {
        return new ArrayList<>(recentItems);
    }
}
```

### 3.3 TreeSet - "排序集合"

**比喻**：就像一个自动整理的书架，所有书都按编号或字母顺序排列。

#### 核心特性
- 底层使用**红黑树**实现
- 元素自动排序
- 查询、插入、删除都是O(log n)
- 不允许null元素
- 实现了NavigableSet接口，支持范围查询

#### 代码示例

```java
import java.util.*;

public class TreeSetDemo {
    public static void main(String[] args) {
        // 1. 基本使用（自然排序）
        Set<Integer> numbers = new TreeSet<>();
        numbers.add(5);
        numbers.add(2);
        numbers.add(8);
        numbers.add(1);
        numbers.add(9);

        System.out.println("自动排序: " + numbers);
        // 输出: [1, 2, 5, 8, 9]

        // 2. 字符串排序
        Set<String> words = new TreeSet<>();
        words.add("banana");
        words.add("apple");
        words.add("cherry");
        words.add("date");

        System.out.println("字母排序: " + words);
        // 输出: [apple, banana, cherry, date]

        // 3. 自定义排序
        Set<Student> students = new TreeSet<>((s1, s2) -> {
            // 按年龄升序
            return Integer.compare(s1.getAge(), s2.getAge());
        });

        students.add(new Student(1, "张三", 20));
        students.add(new Student(2, "李四", 18));
        students.add(new Student(3, "王五", 22));

        System.out.println("\n按年龄排序: " + students);

        // 4. TreeSet特有操作
        TreeSet<Integer> scores = new TreeSet<>();
        scores.addAll(Arrays.asList(60, 70, 80, 90, 100));

        // �围围查询
        System.out.println("\n=== 范围查询 ===");
        System.out.println("小于等于75的: " + scores.headSet(75));
        System.out.println("大于等于75的: " + scores.tailSet(75));
        System.out.println("60到80之间的: " + scores.subSet(60, 80));

        // 导航方法
        System.out.println("\n=== 导航方法 ===");
        System.out.println("大于65的最小值: " + scores.higher(65));
        System.out.println("小于等于65的最大值: " + scores.floor(65));
        System.out.println("最小的: " + scores.first());
        System.out.println("最大的: " + scores.last());

        // 5. 降序排列
        Set<Integer> descNumbers = new TreeSet<>(Collections.reverseOrder());
        descNumbers.addAll(Arrays.asList(1, 2, 3, 4, 5));
        System.out.println("\n降序排列: " + descNumbers);
    }
}

class Student {
    private int id;
    private String name;
    private int age;

    public Student(int id, String name, int age) {
        this.id = id;
        this.name = name;
        this.age = age;
    }

    public int getAge() {
        return age;
    }

    @Override
    public String toString() {
        return "Student{name='" + name + "', age=" + age + "}";
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：排行榜系统
 */
public class Leaderboard {
    private final TreeSet<PlayerScore> scoreboard;

    public Leaderboard() {
        // 按分数降序排列
        this.scoreboard = new TreeSet<>((s1, s2) -> {
            int scoreCompare = Integer.compare(s2.score, s1.score);
            if (scoreCompare != 0) {
                return scoreCompare;
            }
            // 分数相同，按时间升序
            return Long.compare(s1.timestamp, s2.timestamp);
        });
    }

    public void addScore(String playerName, int score) {
        PlayerScore playerScore = new PlayerScore(playerName, score, System.currentTimeMillis());
        scoreboard.add(playerScore);
    }

    // 获取前N名
    public List<PlayerScore> getTopPlayers(int n) {
        List<PlayerScore> topPlayers = new ArrayList<>();
        Iterator<PlayerScore> iterator = scoreboard.iterator();
        int count = 0;

        while (iterator.hasNext() && count < n) {
            topPlayers.add(iterator.next());
            count++;
        }

        return topPlayers;
    }

    // 获取玩家的排名
    public int getPlayerRank(String playerName, int score) {
        PlayerScore target = new PlayerScore(playerName, score, 0);
        return scoreboard.headSet(target, true).size();
    }

    static class PlayerScore {
        String playerName;
        int score;
        long timestamp;

        PlayerScore(String playerName, int score, long timestamp) {
            this.playerName = playerName;
            this.score = score;
            this.timestamp = timestamp;
        }

        @Override
        public String toString() {
            return String.format("%s: %d分", playerName, score);
        }
    }
}

/**
 * 场景2：区间查询系统
 */
public class RangeQuerySystem {
    private final TreeSet<RangeData> data;

    public RangeQuerySystem() {
        this.data = new TreeSet<>(Comparator.comparingInt(RangeData::getValue));
    }

    public void addData(int value, String info) {
        data.add(new RangeData(value, info));
    }

    // 查询指定范围内的数据
    public List<RangeData> queryRange(int min, int max) {
        return new ArrayList<>(data.subSet(
            new RangeData(min, null),
            new RangeData(max + 1, null)
        ));
    }

    // 查询大于指定值的数据
    public List<RangeData> queryGreaterThan(int value) {
        return new ArrayList<>(data.tailSet(
            new RangeData(value + 1, null)
        ));
    }

    static class RangeData {
        private int value;
        private String info;

        RangeData(int value, String info) {
            this.value = value;
            this.info = info;
        }

        public int getValue() {
            return value;
        }

        @Override
        public String toString() {
            return value + ":" + info;
        }
    }
}

/**
 * 场景3：自动完成系统
 */
public class AutoCompleteSystem {
    private final TreeSet<String> dictionary;

    public AutoCompleteSystem() {
        this.dictionary = new TreeSet<>();
    }

    public void addWord(String word) {
        dictionary.add(word.toLowerCase());
    }

    // 获取以prefix开头的建议词
    public List<String> getSuggestions(String prefix, int limit) {
        String from = prefix.toLowerCase();
        String to = prefix.substring(0, prefix.length() - 1) +
                   (char)(prefix.charAt(prefix.length() - 1) + 1);

        NavigableSet<String> suggestions = dictionary.subSet(from, true, to, false);

        List<String> result = new ArrayList<>();
        Iterator<String> iterator = suggestions.iterator();
        int count = 0;

        while (iterator.hasNext() && count < limit) {
            result.add(iterator.next());
            count++;
        }

        return result;
    }
}
```

---

## Map集合详解

### 4.1 HashMap - "哈希表"

**比喻**：就像一个有很多抽屉的柜子，每个抽屉都有编号，通过编号快速找到物品。

#### 核心特性
- 键值对存储
- 底层使用**数组+链表+红黑树**实现
- 查询、插入、删除平均O(1)
- 允许null键和null值
- 不保证顺序
- 非线程安全
- 初始容量16，负载因子0.75

#### 代码示例

```java
import java.util.*;
import java.util.stream.Collectors;

public class HashMapDemo {
    public static void main(String[] args) {
        // 1. 基本操作
        Map<String, Integer> scores = new HashMap<>();
        scores.put("张三", 90);
        scores.put("李四", 85);
        scores.put("王五", 92);
        scores.put("赵六", 88);

        System.out.println("成绩表: " + scores);

        // 2. 获取值
        int score = scores.get("张三");
        System.out.println("张三的成绩: " + score);

        // getOrDefault - 如果不存在返回默认值
        int unknownScore = scores.getOrDefault("钱七", 0);
        System.out.println("钱七的成绩: " + unknownScore);

        // 3. 判断操作
        System.out.println("是否包含张三: " + scores.containsKey("张三"));
        System.out.println("是否包含成绩90: " + scores.containsValue(90));

        // 4. 删除操作
        scores.remove("李四");
        System.out.println("删除李四后: " + scores);

        // 5. 遍历方式
        System.out.println("\n=== 遍历方式 ===");

        // 方式1：遍历键
        System.out.println("遍历键:");
        for (String name : scores.keySet()) {
            System.out.println(name + ": " + scores.get(name));
        }

        // 方式2：遍历值
        System.out.println("\n遍历值:");
        for (Integer value : scores.values()) {
            System.out.println(value);
        }

        // 方式3：遍历键值对（最常用）
        System.out.println("\n遍历键值对:");
        for (Map.Entry<String, Integer> entry : scores.entrySet()) {
            System.out.println(entry.getKey() + ": " + entry.getValue());
        }

        // 方式4：Java 8+ forEach
        System.out.println("\nforEach:");
        scores.forEach((name, value) ->
            System.out.println(name + ": " + value)
        );

        // 6. 计算方法
        System.out.println("\n=== 计算方法 ===");

        // putIfAbsent - 键不存在时才放入
        scores.putIfAbsent("张三", 100);  // 不会覆盖
        scores.putIfAbsent("孙八", 87);    // 会添加
        System.out.println("putIfAbsent后: " + scores);

        // computeIfAbsent - 键不存在时计算值
        Map<String, List<String>> groups = new HashMap<>();
        groups.computeIfAbsent("A组", k -> new ArrayList<>()).add("成员1");
        groups.computeIfAbsent("A组", k -> new ArrayList<>()).add("成员2");
        System.out.println("分组: " + groups);

        // merge - 合并值
        Map<String, Integer> counters = new HashMap<>();
        counters.put("success", 1);
        counters.merge("success", 1, Integer::sum);
        counters.merge("error", 1, Integer::sum);
        System.out.println("计数器: " + counters);

        // 7. 批量操作
        Map<String, Integer> newScores = new HashMap<>();
        newScores.put("周九", 95);
        newScores.put("吴十", 89);

        scores.putAll(newScores);
        System.out.println("\n批量添加后: " + scores);

        // 8. 转换
        Set<String> names = scores.keySet();
        Collection<Integer> values = scores.values();
        Set<Map.Entry<String, Integer>> entries = scores.entrySet();
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：缓存系统
 */
public class CacheSystem<K, V> {
    private final Map<K, V> cache = new HashMap<>();
    private final Map<K, Long> timestamps = new HashMap<>();
    private final long expireTime;

    public CacheSystem(long expireTimeMillis) {
        this.expireTime = expireTimeMillis;
    }

    public void put(K key, V value) {
        cache.put(key, value);
        timestamps.put(key, System.currentTimeMillis());
    }

    public V get(K key) {
        // 检查是否过期
        Long timestamp = timestamps.get(key);
        if (timestamp == null) {
            return null;
        }

        if (System.currentTimeMillis() - timestamp > expireTime) {
            remove(key);
            return null;
        }

        return cache.get(key);
    }

    public void remove(K key) {
        cache.remove(key);
        timestamps.remove(key);
    }

    public void clear() {
        cache.clear();
        timestamps.clear();
    }

    public int size() {
        return cache.size();
    }
}

/**
 * 场景2：频率统计
 */
public class FrequencyAnalyzer {
    public Map<Character, Integer> countCharacters(String text) {
        Map<Character, Integer> frequency = new HashMap<>();

        for (char c : text.toCharArray()) {
            // 使用merge进行计数
            frequency.merge(c, 1, Integer::sum);
        }

        return frequency;
    }

    public Map<String, Integer> countWords(List<String> words) {
        Map<String, Integer> wordCount = new HashMap<>();

        for (String word : words) {
            wordCount.merge(word, 1, Integer::sum);
        }

        return wordCount;
    }

    // 获取频率最高的N个词
    public List<Map.Entry<String, Integer>> getTopWords(
            Map<String, Integer> wordCount, int n) {

        return wordCount.entrySet().stream()
            .sorted((e1, e2) -> e2.getValue().compareTo(e1.getValue()))
            .limit(n)
            .collect(Collectors.toList());
    }
}

/**
 * 场景3：分组统计
 */
public class GroupStatistics {
    static class Order {
        private String category;
        private BigDecimal amount;

        public Order(String category, BigDecimal amount) {
            this.category = category;
            this.amount = amount;
        }

        public String getCategory() {
            return category;
        }

        public BigDecimal getAmount() {
            return amount;
        }
    }

    // 按分类统计订单总额
    public Map<String, BigDecimal> calculateTotalByCategory(List<Order> orders) {
        Map<String, BigDecimal> categoryTotal = new HashMap<>();

        for (Order order : orders) {
            categoryTotal.merge(
                order.getCategory(),
                order.getAmount(),
                BigDecimal::add
            );
        }

        return categoryTotal;
    }

    // 按分类统计订单数量
    public Map<String, Integer> countByCategory(List<Order> orders) {
        Map<String, Integer> categoryCount = new HashMap<>();

        for (Order order : orders) {
            categoryCount.merge(order.getCategory(), 1, Integer::sum);
        }

        return categoryCount;
    }

    // 多级分组
    public Map<String, Map<String, List<Order>>> groupByCategoryAndStatus(
            List<Order> orders) {

        Map<String, Map<String, List<Order>>> result = new HashMap<>();

        for (Order order : orders) {
            String category = order.getCategory();
            String status = "ACTIVE";  // 假设的状态

            result.computeIfAbsent(category, k -> new HashMap<>())
                  .computeIfAbsent(status, k -> new ArrayList<>())
                  .add(order);
        }

        return result;
    }
}

/**
 * 场景4：配置管理
 */
public class ConfigManager {
    private final Map<String, String> configs = new HashMap<>();

    public void setConfig(String key, String value) {
        configs.put(key, value);
    }

    public String getConfig(String key) {
        return configs.get(key);
    }

    public String getConfig(String key, String defaultValue) {
        return configs.getOrDefault(key, defaultValue);
    }

    public int getIntConfig(String key, int defaultValue) {
        String value = configs.get(key);
        if (value == null) {
            return defaultValue;
        }
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException e) {
            return defaultValue;
        }
    }

    public boolean getBooleanConfig(String key, boolean defaultValue) {
        String value = configs.get(key);
        if (value == null) {
            return defaultValue;
        }
        return Boolean.parseBoolean(value);
    }

    public Map<String, String> getAllConfigs() {
        return new HashMap<>(configs);
    }
}
```

### 4.2 LinkedHashMap - "有序的哈希表"

**比喻**：就像一个有编号的柜子，不仅快速存取，还记录了放入的顺序。

#### 核心特性
- 继承自HashMap
- 使用双向链表维护顺序
- 支持两种顺序：插入顺序和访问顺序
- 性能略低于HashMap

#### 代码示例

```java
import java.util.*;

public class LinkedHashMapDemo {
    public static void main(String[] args) {
        // 1. 保持插入顺序
        Map<String, String> insertOrderMap = new LinkedHashMap<>();
        insertOrderMap.put("一月", "January");
        insertOrderMap.put("二月", "February");
        insertOrderMap.put("三月", "March");

        System.out.println("插入顺序: " + insertOrderMap);

        // 2. 保持访问顺序（LRU）
        Map<String, String> accessOrderMap = new LinkedHashMap<>(16, 0.75f, true);
        accessOrderMap.put("key1", "value1");
        accessOrderMap.put("key2", "value2");
        accessOrderMap.put("key3", "value3");

        // 访问key1
        accessOrderMap.get("key1");
        accessOrderMap.get("key3");

        System.out.println("访问顺序: " + accessOrderMap);

        // 3. 实现LRU缓存
        LRUCache<String, String> lruCache = new LRUCache<>(3);
        lruCache.put("A", "Apple");
        lruCache.put("B", "Banana");
        lruCache.put("C", "Cherry");
        System.out.println("\n初始: " + lruCache);

        lruCache.get("A");  // 访问A，A移到末尾
        System.out.println("访问A后: " + lruCache);

        lruCache.put("D", "Date");  // 添加D，最久未使用的B被移除
        System.out.println("添加D后: " + lruCache);
    }

    // LRU缓存实现
    static class LRUCache<K, V> extends LinkedHashMap<K, V> {
        private final int maxSize;

        public LRUCache(int maxSize) {
            super(16, 0.75f, true);  // accessOrder=true
            this.maxSize = maxSize;
        }

        @Override
        protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
            return size() > maxSize;
        }
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：购物车（保持添加顺序）
 */
public class ShoppingCart {
    private final Map<Long, CartItem> items = new LinkedHashMap<>();

    public void addItem(Long productId, String name, int quantity, BigDecimal price) {
        items.compute(productId, (key, existingItem) -> {
            if (existingItem == null) {
                return new CartItem(productId, name, quantity, price);
            } else {
                existingItem.addQuantity(quantity);
                return existingItem;
            }
        });
    }

    public void removeItem(Long productId) {
        items.remove(productId);
    }

    public void updateQuantity(Long productId, int quantity) {
        CartItem item = items.get(productId);
        if (item != null) {
            item.setQuantity(quantity);
        }
    }

    public List<CartItem> getItems() {
        return new ArrayList<>(items.values());
    }

    public BigDecimal getTotalPrice() {
        return items.values().stream()
            .map(CartItem::getTotalPrice)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    public void clear() {
        items.clear();
    }

    static class CartItem {
        private Long productId;
        private String name;
        private int quantity;
        private BigDecimal price;

        public CartItem(Long productId, String name, int quantity, BigDecimal price) {
            this.productId = productId;
            this.name = name;
            this.quantity = quantity;
            this.price = price;
        }

        public void addQuantity(int delta) {
            this.quantity += delta;
        }

        public BigDecimal getTotalPrice() {
            return price.multiply(BigDecimal.valueOf(quantity));
        }

        // getters and setters
    }
}

/**
 * 场景2：会话管理（LRU淘汰）
 */
public class SessionManager {
    private final Map<String, Session> sessions;

    public SessionManager(int maxSessions) {
        // 使用LinkedHashMap实现LRU
        this.sessions = new LinkedHashMap<String, Session>(16, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<String, Session> eldest) {
                return size() > maxSessions;
            }
        };
    }

    public void createSession(String sessionId, User user) {
        Session session = new Session(sessionId, user, System.currentTimeMillis());
        sessions.put(sessionId, session);
    }

    public Session getSession(String sessionId) {
        return sessions.get(sessionId);
    }

    public void removeSession(String sessionId) {
        sessions.remove(sessionId);
    }

    public int getActiveSessionCount() {
        return sessions.size();
    }

    static class Session {
        private String sessionId;
        private User user;
        private long lastAccessTime;

        public Session(String sessionId, User user, long lastAccessTime) {
            this.sessionId = sessionId;
            this.user = user;
            this.lastAccessTime = lastAccessTime;
        }
    }
}

/**
 * 场景3：操作历史记录
 */
public class OperationHistory {
    private final Map<String, Operation> history = new LinkedHashMap<>();
    private final int maxHistory;

    public OperationHistory(int maxHistory) {
        this.maxHistory = maxHistory;
    }

    public void addOperation(String operationId, String description) {
        // 如果历史记录已满，移除最旧的
        if (history.size() >= maxHistory) {
            Iterator<String> iterator = history.keySet().iterator();
            if (iterator.hasNext()) {
                iterator.next();
                iterator.remove();
            }
        }

        history.put(operationId,
            new Operation(operationId, description, System.currentTimeMillis()));
    }

    public List<Operation> getHistory() {
        return new ArrayList<>(history.values());
    }

    public List<Operation> getRecentHistory(int n) {
        List<Operation> all = new ArrayList<>(history.values());
        return all.subList(Math.max(0, all.size() - n), all.size());
    }

    static class Operation {
        private String operationId;
        private String description;
        private long timestamp;

        public Operation(String operationId, String description, long timestamp) {
            this.operationId = operationId;
            this.description = description;
            this.timestamp = timestamp;
        }
    }
}
```

### 4.3 TreeMap - "排序的Map"

**比喻**：就像一个自动整理的字典，所有词条都按字母顺序排列。

#### 核心特性
- 底层使用**红黑树**实现
- 键自动排序
- 查询、插入、删除都是O(log n)
- 实现了NavigableMap接口
- 不允许null键

#### 代码示例

```java
import java.util.*;

public class TreeMapDemo {
    public static void main(String[] args) {
        // 1. 基本使用（自然排序）
        Map<String, Integer> treeMap = new TreeMap<>();
        treeMap.put("banana", 3);
        treeMap.put("apple", 5);
        treeMap.put("cherry", 2);
        treeMap.put("date", 4);

        System.out.println("按键排序: " + treeMap);
        // 输出: {apple=5, banana=3, cherry=2, date=4}

        // 2. 自定义排序
        Map<Student, Integer> studentScores = new TreeMap<>((s1, s2) -> {
            // 按分数降序
            return Integer.compare(s2.score, s1.score);
        });

        studentScores.put(new Student("张三", 90), 90);
        studentScores.put(new Student("李四", 85), 85);
        studentScores.put(new Student("王五", 92), 92);

        System.out.println("按分数排序: " + studentScores);

        // 3. TreeMap特有操作
        TreeMap<Integer, String> numberedMap = new TreeMap<>();
        numberedMap.put(10, "十");
        numberedMap.put(20, "二十");
        numberedMap.put(30, "三十");
        numberedMap.put(40, "四十");

        System.out.println("\n=== 范围查询 ===");
        System.out.println("小于25: " + numberedMap.headMap(25));
        System.out.println("大于等于25: " + numberedMap.tailMap(25));
        System.out.println("15到35之间: " + numberedMap.subMap(15, 35));

        // 4. 导航方法
        System.out.println("\n=== 导航方法 ===");
        System.out.println("小于等于25的最大键: " + numberedMap.floorKey(25));
        System.out.println("大于等于25的最小键: " + numberedMap.ceilingKey(25));
        System.out.println("严格小于25的最大键: " + numberedMap.lowerKey(25));
        System.out.println("严格大于25的最小键: " + numberedMap.higherKey(25));

        // 5. 降序Map
        NavigableMap<Integer, String> descendingMap = numberedMap.descendingMap();
        System.out.println("\n降序Map: " + descendingMap);

        // 6. firstEntry和lastEntry
        System.out.println("\n第一个: " + numberedMap.firstEntry());
        System.out.println("最后一个: " + numberedMap.lastEntry());

        // 7. pollFirstEntry和pollLastEntry
        Map.Entry<Integer, String> first = numberedMap.pollFirstEntry();
        Map.Entry<Integer, String> last = numberedMap.pollLastEntry();
        System.out.println("\n移除第一个: " + first);
        System.out.println("移除最后一个: " + last);
        System.out.println("剩余: " + numberedMap);
    }

    static class Student {
        String name;
        int score;

        public Student(String name, int score) {
            this.name = name;
            this.score = score;
        }

        @Override
        public String toString() {
            return name + "(" + score + ")";
        }
    }
}
```

#### 实际应用场景

```java
/**
 * 场景1：区间查询系统
 */
public class RangeQuerySystem<K extends Comparable<K>, V> {
    private final NavigableMap<K, V> data = new TreeMap<>();

    public void put(K key, V value) {
        data.put(key, value);
    }

    public V get(K key) {
        return data.get(key);
    }

    // 查询指定范围内的所有数据
    public List<V> getRange(K from, K to) {
        return new ArrayList<>(data.subMap(from, true, to, true).values());
    }

    // 查询大于等于指定值的数据
    public List<V> getGreaterOrEqual(K key) {
        return new ArrayList<>(data.tailMap(key, true).values());
    }

    // 查询小于等于指定值的数据
    public List<V> getLessOrEqual(K key) {
        return new ArrayList<>(data.headMap(key, true).values());
    }

    // 查找最接近的目标
    public V findClosest(K target) {
        Map.Entry<K, V> floor = data.floorEntry(target);
        Map.Entry<K, V> ceiling = data.ceilingEntry(target);

        if (floor == null) return ceiling.getValue();
        if (ceiling == null) return floor.getValue();

        // 比较哪个更接近
        K floorKey = floor.getKey();
        K ceilingKey = ceiling.getKey();

        if (target.compareTo(floorKey) < ceilingKey.compareTo(target)) {
            return floor.getValue();
        } else {
            return ceiling.getValue();
        }
    }
}

/**
 * 场景2：时间窗口数据统计
 */
public class TimeWindowStats {
    private final NavigableMap<Long, Metric> metrics = new TreeMap<>();

    public void addMetric(long timestamp, double value) {
        metrics.put(timestamp, new Metric(timestamp, value));
    }

    // 获取时间窗口内的数据
    public List<Metric> getMetricsInWindow(long start, long end) {
        return new ArrayList<>(
            metrics.subMap(start, true, end, true).values()
        );
    }

    // 计算时间窗口内的平均值
    public double getAverageInWindow(long start, long end) {
        Collection<Metric> windowMetrics =
            metrics.subMap(start, true, end, true).values();

        if (windowMetrics.isEmpty()) {
            return 0.0;
        }

        return windowMetrics.stream()
            .mapToDouble(Metric::getValue)
            .average()
            .orElse(0.0);
    }

    // 清理过期数据
    public void cleanupOldData(long expireTimestamp) {
        metrics.headMap(expireTimestamp).clear();
    }

    static class Metric {
        private long timestamp;
        private double value;

        public Metric(long timestamp, double value) {
            this.timestamp = timestamp;
            this.value = value;
        }

        public double getValue() {
            return value;
        }
    }
}

/**
 * 场景3：分级收费系统
 */
public class TieredPricingSystem {
    // 阈值 -> 价格
    private final NavigableMap<Integer, BigDecimal> tierPrices = new TreeMap<>();

    public TieredPricingSystem() {
        // 初始化价格阶梯
        tierPrices.put(0, new BigDecimal("10.00"));      // 0-100
        tierPrices.put(100, new BigDecimal("8.00"));     // 100-500
        tierPrices.put(500, new BigDecimal("6.00"));     // 500-1000
        tierPrices.put(1000, new BigDecimal("5.00"));    // 1000以上
    }

    // 计算总价（分段计价）
    public BigDecimal calculatePrice(int quantity) {
        BigDecimal totalPrice = BigDecimal.ZERO;
        int remaining = quantity;

        // 从最高档位开始
        Map.Entry<Integer, BigDecimal> currentTier = tierPrices.floorEntry(quantity);

        while (remaining > 0) {
            Integer tierThreshold = currentTier.getKey();
            BigDecimal tierPrice = currentTier.getValue();

            // 获取下一档位
            Map.Entry<Integer, BigDecimal> lowerTier = tierPrices.lowerEntry(tierThreshold);

            int tierStart = (lowerTier != null) ? lowerTier.getKey() : 0;
            int tierQuantity = remaining - tierStart;

            totalPrice = totalPrice.add(
                tierPrice.multiply(BigDecimal.valueOf(tierQuantity))
            );

            remaining = tierStart;
            currentTier = lowerTier;
        }

        return totalPrice;
    }

    // 获取适用的单价
    public BigDecimal getApplicablePrice(int quantity) {
        Map.Entry<Integer, BigDecimal> entry = tierPrices.floorEntry(quantity);
        return entry.getValue();
    }
}
```

---

## 集合工具类

### 5.1 Collections工具类

```java
import java.util.*;

public class CollectionsDemo {
    public static void main(String[] args) {
        List<Integer> numbers = new ArrayList<>(Arrays.asList(3, 1, 4, 1, 5, 9, 2, 6));

        // 1. 排序
        Collections.sort(numbers);
        System.out.println("升序排序: " + numbers);

        Collections.sort(numbers, Collections.reverseOrder());
        System.out.println("降序排序: " + numbers);

        // 2. 二分查找（必须先排序）
        Collections.sort(numbers);
        int index = Collections.binarySearch(numbers, 5);
        System.out.println("5的位置: " + index);

        // 3. 打乱
        Collections.shuffle(numbers);
        System.out.println("打乱后: " + numbers);

        // 4. 反转
        Collections.reverse(numbers);
        System.out.println("反转后: " + numbers);

        // 5. 旋转
        Collections.rotate(numbers, 2);
        System.out.println("右移2位: " + numbers);

        // 6. 替换
        Collections.replaceAll(numbers, 1, 100);
        System.out.println("替换1为100: " + numbers);

        // 7. 填充
        Collections.fill(numbers, 0);
        System.out.println("填充为0: " + numbers);

        // 8. 不可修改集合
        List<String> immutable = Collections.unmodifiableList(
            new ArrayList<>(Arrays.asList("A", "B", "C"))
        );
        // immutable.add("D");  // 抛出异常

        // 9. 单例集合
        Set<String> singleton = Collections.singleton("ONLY");
        List<Integer> singletonList = Collections.singletonList(1);

        // 10. 空集合
        List<String> emptyList = Collections.emptyList();
        Set<String> emptySet = Collections.emptySet();

        // 11. 同步集合（线程安全）
        List<String> syncList = Collections.synchronizedList(new ArrayList<>());
        Set<String> syncSet = Collections.synchronizedSet(new HashSet<>());
        Map<String, String> syncMap = Collections.synchronizedMap(new HashMap<>());

        // 12. 查找极值
        List<Integer> nums = Arrays.asList(3, 1, 4, 1, 5, 9);
        System.out.println("最大值: " + Collections.max(nums));
        System.out.println("最小值: " + Collections.min(nums));

        // 13. 频率统计
        System.out.println("1出现的次数: " + Collections.frequency(nums, 1));

        // 14. 获取不可变的枚举集合
        List<Integer> enumList = Collections.enumeration(
            Arrays.asList(1, 2, 3)
        );
    }
}
```

### 5.2 Arrays工具类

```java
import java.util.*;

public class ArraysDemo {
    public static void main(String[] args) {
        // 1. 排序
        int[] arr1 = {3, 1, 4, 1, 5, 9, 2, 6};
        Arrays.sort(arr1);
        System.out.println("排序后: " + Arrays.toString(arr1));

        // 2. 二分查找
        int index = Arrays.binarySearch(arr1, 5);
        System.out.println("5的位置: " + index);

        // 3. 填充
        int[] arr2 = new int[5];
        Arrays.fill(arr2, 10);
        System.out.println("填充后: " + Arrays.toString(arr2));

        // 4. 复制
        int[] arr3 = Arrays.copyOf(arr1, 10);  // 扩容
        int[] arr4 = Arrays.copyOfRange(arr1, 2, 6);  // 部分复制

        // 5. 比较
        int[] arr5 = {1, 2, 3};
        int[] arr6 = {1, 2, 3};
        System.out.println("arr5 equals arr6: " + Arrays.equals(arr5, arr6));

        // 6. 转List
        Integer[] arr7 = {1, 2, 3, 4, 5};
        List<Integer> list = Arrays.asList(arr7);
        // 注意：asList返回的List是固定大小的

        // 7. 转集合（可变）
        List<Integer> mutableList = new ArrayList<>(Arrays.asList(arr7));

        // 8. 并行排序（大数组时更快）
        int[] largeArray = new int[1000000];
        Arrays.parallelSort(largeArray);

        // 9. 所有元素是否满足条件
        int[] arr8 = {2, 4, 6, 8, 10};
        boolean allEven = Arrays.stream(arr8).allMatch(n -> n % 2 == 0);
        System.out.println("全是偶数: " + allEven);
    }
}
```

---

## 性能对比与选择

### 6.1 时间复杂度对比

| 操作 | ArrayList | LinkedList | HashSet | LinkedHashSet | TreeSet | HashMap | LinkedHashMap | TreeMap |
|-----|-----------|------------|---------|---------------|---------|---------|---------------|---------|
| 添加 | O(1)* | O(1) | O(1) | O(1) | O(log n) | O(1) | O(1) | O(log n) |
| 删除 | O(n) | O(1)* | O(1) | O(1) | O(log n) | O(1) | O(1) | O(log n) |
| 查找 | O(1) | O(n) | O(1) | O(1) | O(log n) | O(1) | O(1) | O(log n) |
| 按索引查找 | O(1) | O(n) | - | - | - | - | - | - |

*注：ArrayList添加时可能需要扩容，LinkedList删除时需要先找到位置*

### 6.2 空间复杂度对比

| 集合类型 | 空间开销 | 说明 |
|---------|---------|------|
| ArrayList | 低 | 连续内存，无额外开销 |
| LinkedList | 高 | 每个元素需要存储前后指针 |
| HashSet | 中 | 需要维护哈希表 |
| LinkedHashSet | 中高 | 额外维护链表 |
| TreeSet | 高 | 红黑树，每个节点需要存储父子指针和颜色 |
| HashMap | 中 | 需要维护哈希表 |
| LinkedHashMap | 中高 | 额外维护链表 |
| TreeMap | 高 | 红黑树结构 |

### 6.3 选择决策树

```
需要存储键值对？
├─ 是 → 需要排序？
│       ├─ 是 → TreeMap
│       ├─ 否 → 需要保持插入顺序？
│       │       ├─ 是 → LinkedHashMap
│       │       └─ 否 → HashMap（默认首选）
│
└─ 否 → 元素可以重复？
        ├─ 是 → 频繁查询还是增删？
        │       ├─ 查询多 → ArrayList
        │       └─ 增删多 → LinkedList
        │
        └─ 否 → 需要排序？
                ├─ 是 → TreeSet
                └─ 否 → 需要保持插入顺序？
                        ├─ 是 → LinkedHashSet
                        └─ 否 → HashSet（默认首选）
```

---

## 常见问题与最佳实践

### 7.1 遍历时删除元素

```java
/**
 * 错误示范
 */
public class WrongWayToRemove {
    public static void main(String[] args) {
        List<String> list = new ArrayList<>(Arrays.asList("A", "B", "C", "D"));

        // 错误1：使用普通for循环删除
        for (int i = 0; i < list.size(); i++) {
            if (list.get(i).equals("B")) {
                list.remove(i);  // 可能跳过元素
            }
        }

        // 错误2：使用增强for循环删除
        for (String item : list) {
            if (item.equals("C")) {
                list.remove(item);  // 抛出ConcurrentModificationException
            }
        }
    }
}

/**
 * 正确做法
 */
public class CorrectWayToRemove {
    public static void main(String[] args) {
        List<String> list = new ArrayList<>(Arrays.asList("A", "B", "C", "D"));

        // 方法1：使用Iterator（推荐）
        Iterator<String> iterator = list.iterator();
        while (iterator.hasNext()) {
            String item = iterator.next();
            if (item.equals("B")) {
                iterator.remove();  // 安全删除
            }
        }

        // 方法2：使用removeIf（Java 8+，最简洁）
        list.removeIf(item -> item.equals("C"));

        // 方法3：使用Stream过滤（创建新集合）
        List<String> filtered = list.stream()
            .filter(item -> !item.equals("D"))
            .collect(Collectors.toList());

        // 方法4：倒序遍历删除
        for (int i = list.size() - 1; i >= 0; i--) {
            if (list.get(i).equals("A")) {
                list.remove(i);
            }
        }
    }
}
```

### 7.2 集合初始化

```java
/**
 * 初始化最佳实践
 */
public class CollectionInit {
    public static void main(String[] args) {
        // 1. 指定初始容量（性能优化）
        List<String> list = new ArrayList<>(1000);  // 避免扩容
        Set<String> set = new HashSet<>(1000);
        Map<String, String> map = new HashMap<>(1000);

        // 2. 使用不可变集合（Java 9+）
        List<String> immutableList = List.of("A", "B", "C");
        Set<String> immutableSet = Set.of("A", "B", "C");
        Map<String, Integer> immutableMap = Map.of("A", 1, "B", 2);

        // 3. 使用Guava（推荐）
        // List<String> list = Lists.newArrayList("A", "B", "C");
        // Set<String> set = Sets.newHashSet("A", "B", "C");

        // 4. 使用双括号初始化（不推荐，内存泄漏风险）
        // List<String> list = new ArrayList<String>() {{
        //     add("A");
        //     add("B");
        //     add("C");
        // }};
    }
}
```

### 7.3 集合转数组

```java
/**
 * 集合转数组的正确方式
 */
public class CollectionToArray {
    public static void main(String[] args) {
        List<String> list = new ArrayList<>();
        list.add("A");
        list.add("B");
        list.add("C");

        // 方式1：推荐（类型安全）
        String[] array1 = list.toArray(new String[0]);

        // 方式2：指定大小（更高效）
        String[] array2 = list.toArray(new String[list.size()]);

        // 方式3：不推荐（返回Object数组）
        Object[] array3 = list.toArray();
    }
}
```

### 7.4 数组转集合

```java
/**
 * 数组转集合的正确方式
 */
public class ArrayToCollection {
    public static void main(String[] args) {
        String[] array = {"A", "B", "C"};

        // 方式1：Arrays.asList（返回固定大小List）
        List<String> list1 = Arrays.asList(array);
        // list1.add("D");  // 抛出异常

        // 方式2：创建新ArrayList（可修改）
        List<String> list2 = new ArrayList<>(Arrays.asList(array));
        list2.add("D");  // OK

        // 方式3：使用Stream（Java 8+）
        List<String> list3 = Arrays.stream(array).collect(Collectors.toList());

        // 方式4：使用Collections.addAll
        List<String> list4 = new ArrayList<>();
        Collections.addAll(list4, array);
    }
}
```

### 7.5 集合的线程安全

```java
import java.util.*;
import java.util.concurrent.*;

/**
 * 线程安全的集合使用
 */
public class ThreadSafeCollections {
    public static void main(String[] args) {
        // 1. 使用Collections工具类（同步包装）
        List<String> syncList = Collections.synchronizedList(new ArrayList<>());
        Set<String> syncSet = Collections.synchronizedSet(new HashSet<>());
        Map<String, String> syncMap = Collections.synchronizedMap(new HashMap<>());

        // 2. 使用并发集合（推荐）
        List<String> concurrentList = new CopyOnWriteArrayList<>();
        Set<String> concurrentSet = new ConcurrentSkipListSet<>();
        Map<String, String> concurrentMap = new ConcurrentHashMap<>();

        // 3. 并发队列
        Queue<String> concurrentQueue = new ConcurrentLinkedQueue<>();
        BlockingQueue<String> blockingQueue = new ArrayBlockingQueue<>(100);

        // 4. 注意：遍历同步集合时仍需手动同步
        List<String> list = Collections.synchronizedList(new ArrayList<>());
        synchronized (list) {  // 必须同步
            for (String item : list) {
                // 处理
            }
        }

        // 5. CopyOnWriteArrayList遍历时不需要同步
        CopyOnWriteArrayList<String> cowList = new CopyOnWriteArrayList<>();
        for (String item : cowList) {  // 安全
            // 处理
        }
    }
}
```

### 7.6 避免的常见错误

```java
/**
 * 常见错误示例
 */
public class CommonMistakes {
    public static void main(String[] args) {
        // 错误1：使用float或double作为HashMap的键
        Map<Double, String> badMap = new HashMap<>();
        badMap.put(0.1, "one");
        // badMap.get(0.1);  // 可能找不到

        // 正确：使用String或包装类
        Map<String, String> goodMap = new HashMap<>();
        goodMap.put("0.1", "one");

        // 错误2：忘记实现hashCode和equals
        Set<Person> people = new HashSet<>();
        people.add(new Person("张三"));
        // people.contains(new Person("张三"));  // 返回false

        // 正确：正确实现hashCode和equals
        class Person {
            String name;

            Person(String name) {
                this.name = name;
            }

            @Override
            public boolean equals(Object o) {
                if (this == o) return true;
                if (o == null || getClass() != o.getClass()) return false;
                Person person = (Person) o;
                return Objects.equals(name, person.name);
            }

            @Override
            public int hashCode() {
                return Objects.hash(name);
            }
        }

        // 错误3：在HashSet中使用可变对象
        class MutablePerson {
            String name;
            MutablePerson(String name) { this.name = name; }
        }

        Set<MutablePerson> mutableSet = new HashSet<>();
        MutablePerson p = new MutablePerson("张三");
        mutableSet.add(p);
        p.name = "李四";  // 修改了name
        // mutableSet.contains(p);  // 可能找不到

        // 错误4：集合作为Map的键但修改了内容
        List<String> key = new ArrayList<>(Arrays.asList("A", "B"));
        Map<List<String>, String> map = new HashMap<>();
        map.put(key, "value");
        key.add("C");  // 修改了key
        // map.get(key);  // 找不到
    }
}
```

### 7.7 性能优化技巧

```java
/**
 * 集合性能优化
 */
public class PerformanceOptimization {
    public static void main(String[] args) {
        // 1. 预设容量避免扩容
        int expectedSize = 10000;
        List<String> list = new ArrayList<>(expectedSize);
        Set<String> set = new HashSet<>(expectedSize);
        Map<String, String> map = new HashMap<>(expectedSize);

        // 2. 使用EnumSet替代HashSet
        enum Color { RED, GREEN, BLUE }
        Set<Color> colors = EnumSet.of(Color.RED, Color.GREEN);

        // 3. 使用原始类型集合（避免装箱）
        // IntStream.of(1, 2, 3).toArray();

        // 4. 延迟初始化
        private volatile List<String> lazyList;

        public List<String> getLazyList() {
            if (lazyList == null) {
                synchronized (this) {
                    if (lazyList == null) {
                        lazyList = new ArrayList<>();
                    }
                }
            }
            return lazyList;
        }

        // 5. 使用空集合代替null
        public List<String> getItems() {
            // 不要返回null
            return Collections.emptyList();
        }

        // 6. 批量操作
        List<String> list = new ArrayList<>();
        list.addAll(Arrays.asList("A", "B", "C"));  // 批量添加
        list.removeAll(Arrays.asList("A", "B"));   // 批量删除
        list.retainAll(Arrays.asList("C"));         // 批量保留

        // 7. 使用迭代器而非索引访问LinkedList
        LinkedList<String> linkedList = new LinkedList<>();
        // 慢
        // for (int i = 0; i < linkedList.size(); i++) {
        //     linkedList.get(i);
        // }

        // 快
        // for (String item : linkedList) {
        //     // 处理
        // }
    }
}
```

---

## 总结

### 快速选择指南

1. **List选择**
   - 需要频繁查询 → ArrayList
   - 需要频繁增删 → LinkedList
   - 多线程环境 → CopyOnWriteArrayList

2. **Set选择**
   - 需要快速查找、去重 → HashSet（默认）
   - 需要保持插入顺序 → LinkedHashSet
   - 需要排序 → TreeSet
   - 枚举类型 → EnumSet

3. **Map选择**
   - 键值对存储 → HashMap（默认）
   - 需要保持插入顺序 → LinkedHashMap
   - 需要排序 → TreeMap
   - 多线程环境 → ConcurrentHashMap

### 记忆口诀

```
数组查询快，链表增删强
哈希查找快，树形有序讲
并发用Copy，延迟初始化
容量预设好，性能更优化
```

希望这份详细的Java集合框架详解能帮助你更好地理解和使用Java集合！