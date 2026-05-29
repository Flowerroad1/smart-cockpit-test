# smart-cockpit-test

智能座舱自动化测试平台骨架。

## 目录结构

- `app/` - 核心应用包
  - `can/` - CAN 总线相关逻辑
  - `logger/` - 日志功能
  - `monitor/` - 监控与健康检查
  - `socket/` - TCP 车机通信模拟
  - `serial/` - 串口通信
  - `report/` - 报表与结果生成
- `tests/` - 测试代码
- `configs/` - 配置文件
- `logs/` - 日志输出目录
- `reports/` - 测试报告目录

## 说明

- `main.py` - 应用程序入口
- `requirements.txt` - 项目依赖清单
- `pytest.ini` - Pytest 配置
- `README.md` - 项目说明

## 第二阶段：日志异常监控系统

- `app/monitor/log_monitor.py` - 日志扫描与异常关键词检测
- `tests/test_monitor.py` - 针对 `LogMonitor` 的自动化测试
- `main.py` - 增加 `LogMonitor` 示例调用，输出是否检测到日志错误

## 第三阶段：实时日志监控系统

- `app/monitor/log_monitor.py` - 升级为支持线程的实时监控
  - `start_monitoring()` - 启动后台监控线程
  - `stop_monitoring()` - 优雅停止监控线程
  - 每秒扫描一次日志文件
  - 检测到错误时输出 `[ALERT]` 报警日志
  - 避免重复报警同一行日志
- `tests/test_monitor.py` - 增加实时监控相关的单元测试
- `main.py` - 演示实时监控的使用方式

## 第四阶段：CAN 总线模拟系统

- `app/can/can_manager.py` - CAN 总线队列模拟
  - `CanManager` 类：支持发送/接收 CAN 消息
  - `CanSignal` 数据类：定义 CAN 信号（can_id, name, data）
  - 3 个车载信号：Door Open、AC ON、Volume UP
  - `send_message()` - 发送信号消息
  - `receive_message()` - 接收信号消息
  - `get_supported_signals()` - 获取支持的信号列表
  - 发送/接收时自动写入日志
- `tests/test_can.py` - CAN 管理器的单元测试
- `main.py` - 演示 CAN 总线模拟的使用

## 第五阶段：自动化测试报告系统

- 集成 `allure-pytest`，测试结果默认输出到 `reports/allure-results/`
- 集成 `pytest-html`，HTML 报告默认输出到 `reports/html/report.html`
- `tests/` 下测试用例增加 Allure 注解，CAN 测试包含 `feature`、`story`、`severity`
- `pytest.ini` 统一管理测试路径、Allure 结果目录和 HTML 报告生成配置

### Allure 安装方法

1. 安装 Python 依赖：

   ```bash
   pip install -r requirements.txt
   ```

2. 安装 Allure 命令行工具：

   - Windows 推荐使用 Scoop：

     ```powershell
     scoop install allure
     ```

   - macOS 推荐使用 Homebrew：

     ```bash
     brew install allure
     ```

   - 也可以从 Allure 官方发布页下载并配置到系统 `PATH`。

### 生成报告命令

运行全部测试并生成 Allure 原始结果和 pytest HTML 报告：

```bash
pytest
```

生成并打开 Allure 可视化报告：

```bash
allure serve reports/allure-results
```

生成静态 Allure 报告：

```bash
allure generate reports/allure-results -o reports/allure-report --clean
```

## 第六阶段：Socket 车机通信模拟系统

- `app/socket/socket_server.py` - TCP 服务端通信模拟
  - 默认监听 `127.0.0.1:5001`
  - `start()` - 启动后台服务线程
  - `stop()` - 停止服务并退出后台线程
  - 接收客户端消息并保存到 `received_messages`
  - 收到消息后返回 `ACK`
  - 使用项目 logger 记录启动、连接、收发和异常日志
- `app/socket/socket_client.py` - TCP 客户端通信模拟
  - `connect()` - 连接服务端
  - `send_message(message)` - 发送消息并接收 `ACK`
  - `close()` - 关闭客户端连接
- `tests/test_socket.py` - Socket 通信自动化测试，使用随机端口避免端口冲突
- `main.py` - 演示发送 `cockpit_status:ready` 并打印 ACK 通信结果

### 运行命令

启动智能座舱测试平台演示：

```bash
python main.py
```

### 测试命令

运行全部测试，并生成 Allure 原始结果和 pytest HTML 报告：

```bash
pytest
```

仅运行 Socket 通信测试：

```bash
pytest tests/test_socket.py
```

## 第七阶段：GitHub Actions CI 自动化流水线

- `.github/workflows/ci.yml` - GitHub Actions CI 配置
- push 到 `master` 或 pull request 到 `master` 时自动触发
- 使用 `ubuntu-latest` 和 Python `3.11`
- 自动执行依赖安装与 `pytest`
- 自动生成 HTML 测试报告：`reports/html/report.html`
- 自动上传测试产物：
  - `reports/html/report.html`
  - `logs/system.log`
- 如果 `logs/system.log` 不存在，CI 会自动创建空日志文件，不影响流水线结果

### 查看 Actions 结果

1. 打开 GitHub 仓库页面
2. 点击顶部 `Actions`
3. 选择 `Smart Cockpit CI`
4. 打开对应运行记录查看 pytest 结果
5. 在页面底部 `Artifacts` 下载 `smart-cockpit-test-report`

## 第八阶段：Docker 容器化部署

- `Dockerfile` - 基于 `python:3.11-slim` 构建测试运行镜像
- `.dockerignore` - 排除虚拟环境、缓存、日志、报告和 Git 元数据
- 容器启动时自动创建 `reports/html` 和 `logs` 目录
- 默认运行 pytest 并生成自包含 HTML 测试报告：`reports/html/report.html`

### Docker 构建命令

```bash
docker build -t smart-cockpit-test .
```

### Docker 运行命令

```bash
docker run --rm smart-cockpit-test
```

### 导出 HTML 报告

将容器内的 `reports/html` 挂载到本机目录，运行完成后可直接查看生成的 HTML 报告：

```bash
docker run --rm -v "%cd%/reports/html:/app/reports/html" smart-cockpit-test
```

Linux 或 macOS 可使用：

```bash
docker run --rm -v "$(pwd)/reports/html:/app/reports/html" smart-cockpit-test
```

## 第九阶段：docker-compose 多服务部署

- `docker-compose.yml` - 定义 `smart-cockpit-test` 服务
- 使用当前目录构建镜像，并复用现有 `Dockerfile`
- 挂载本地 `./reports` 到容器 `/app/reports`
- 挂载本地 `./logs` 到容器 `/app/logs`
- 设置环境变量 `PYTHONUNBUFFERED=1`
- 默认运行 pytest 并生成 HTML 报告：`reports/html/report.html`

### docker compose build

```bash
docker compose build
```

### docker compose up

```bash
docker compose up
```

### 查看 HTML 报告

运行完成后，在本地打开：

```bash
reports/html/report.html
```

## 第16阶段：Linux 自动化部署

- `deploy/run_tests.sh` - 创建 `reports/html` 和 `logs` 目录，并运行 pytest 生成 HTML 报告
- `deploy/start_api.sh` - 启动 FastAPI 服务
- `deploy/start_dashboard.sh` - 启动 Streamlit Dashboard
- `deploy/smart-cockpit-test.service` - systemd 服务示例，默认启动 API
- 不影响 Windows 本地运行、GitHub Actions、Jenkins、Docker 或 docker-compose

### Linux 部署步骤

```bash
cd /opt/smart-cockpit-test
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
chmod +x deploy/*.sh
```

### 运行测试脚本

```bash
./deploy/run_tests.sh
```

### 启动 API

```bash
./deploy/start_api.sh
```

API 地址：

```text
http://<server-ip>:8000/docs
```

### 启动 Dashboard

```bash
./deploy/start_dashboard.sh
```

Dashboard 地址：

```text
http://<server-ip>:8501
```

### systemd 服务安装说明

```bash
sudo cp deploy/smart-cockpit-test.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable smart-cockpit-test
sudo systemctl start smart-cockpit-test
sudo systemctl status smart-cockpit-test
```

## 第17阶段：Prometheus 监控指标系统

- `requirements.txt` 增加 `prometheus-client`
- FastAPI 新增 `GET /metrics` 接口，返回 Prometheus 文本格式指标
- Prometheus metrics 可用于监控 API 请求量、ECU 数量、故障数量和测试触发次数
- 当前指标包括：
  - `smart_cockpit_api_requests_total`
  - `smart_cockpit_ecu_count`
  - `smart_cockpit_fault_count`
  - `smart_cockpit_test_run_total`
- 每次访问 API 都会增加 request counter
- 调用 `/test/run` 会增加 test counter
- `smart_cockpit_fault_count` 会根据当前 ECU fault 状态动态计算

### metrics 地址

启动 FastAPI 后访问：

```text
http://127.0.0.1:8000/metrics
```

也可以使用 curl：

```bash
curl http://127.0.0.1:8000/metrics
```

## 第10阶段：真实 CAN 协议能力升级

- `requirements.txt` 增加 `python-can`
- `app/can/virtual_can_manager.py` - 基于 python-can virtual interface 的虚拟 CAN 总线管理器
- 使用 `can.interface.Bus(interface="virtual", channel="smart_cockpit")`
- 支持 3 个真实风格 CAN 信号：
  - `Door Open`：`0x100`，数据 `[0x01, 0x00, 0x00, 0x00]`
  - `AC ON`：`0x200`，数据 `[0x01, 0x18, 0x00, 0x00]`
  - `Volume UP`：`0x300`，数据 `[0x01, 0x00, 0x00, 0x00]`
- 提供 `get_supported_signals()`、`build_message()`、`send_message()`、`receive_message()`、`shutdown()` 方法
- `tests/test_virtual_can.py` 覆盖信号查询、消息构建、收发、未知信号异常和接收超时
- `main.py` 增加 virtual CAN 演示，原有 `app/can/can_manager.py` 队列模拟保留

### 运行 virtual CAN 测试

```bash
pytest tests/test_virtual_can.py
```

### 运行全部测试并生成 HTML 报告

```bash
pytest --html=reports/html/report.html --self-contained-html
```

## 第18阶段：Prometheus + Grafana 企业监控栈

- `monitoring/prometheus.yml` 定义 Prometheus 抓取配置
- Prometheus 每 5 秒抓取一次 FastAPI metrics
- 监控目标为本机 FastAPI 服务：`host.docker.internal:8000`
- `docker-compose.yml` 新增 `prometheus` 和 `grafana` 服务，原有 `smart-cockpit-test` 服务保持不变

### 启动 FastAPI

```bash
uvicorn app.api.server:app --reload
```

FastAPI Swagger 地址：

```text
http://127.0.0.1:8000/docs
```

Metrics 地址：

```text
http://127.0.0.1:8000/metrics
```

### 启动 Prometheus + Grafana

```bash
docker compose up prometheus grafana
```

Prometheus 地址：

```text
http://localhost:9090
```

Grafana 地址：

```text
http://localhost:3000
```

Grafana 默认账号：

```text
admin
```

Grafana 默认密码：

```text
admin
```

### Grafana 添加 Prometheus datasource

在 Grafana 中添加 Prometheus 数据源，URL 填写：

```text
http://prometheus:9090
```

### 示例 metrics

- `smart_cockpit_api_requests_total`
- `smart_cockpit_ecu_count`
- `smart_cockpit_fault_count`
- `smart_cockpit_test_run_total`

## 第13阶段：FastAPI REST API 测试平台

- `app/api/server.py` - FastAPI REST API 服务入口
- 使用已有 `EcuSimulator` 提供 ECU 平台化控制能力
- 支持接口：
  - `GET /health`
  - `GET /ecu/status`
  - `POST /ecu/signal`
  - `POST /ecu/fault`
  - `POST /ecu/fault/clear`
  - `POST /test/run`
- 使用 Pydantic 定义 ECU 信号设置、故障注入和故障清除请求模型
- `tests/test_api.py` 使用 `fastapi.testclient` 覆盖全部接口

### API 启动命令

```bash
uvicorn app.api.server:app --reload
```

### Swagger 文档地址

```text
http://127.0.0.1:8000/docs
```

### API 测试命令

```bash
pytest tests/test_api.py
```

## 第14阶段：Web 可视化监控平台

- `requirements.txt` 增加 `streamlit` 和 `requests`
- `app/dashboard/dashboard.py` - Streamlit Web Dashboard
- Dashboard 功能：
  - 显示 API 健康状态
  - 显示 ECU 当前状态
  - 设置 ECU 信号
  - 注入 ECU 故障
  - 清除 ECU 故障
  - 触发测试执行
  - 显示 API 返回结果
  - 显示测试报告路径：`reports/html/report.html`
- Dashboard 通过 HTTP 调用 FastAPI 服务
- 如果 API 未启动，页面会显示友好提示
- `tests/test_dashboard.py` 验证 Dashboard 文件和必要函数存在，不强制启动 Streamlit

### 启动 API

```bash
uvicorn app.api.server:app --reload
```

### 启动 Dashboard

```bash
streamlit run app/dashboard/dashboard.py
```

### Dashboard 地址

```text
http://localhost:8501
```

## 第15阶段：Jenkins Pipeline 支持

- `Jenkinsfile` - Jenkins declarative pipeline 配置文件
- 当前阶段不要求本地安装 Jenkins
- Pipeline 基本流程：
  - `Checkout`：拉取仓库代码
  - `Setup Python`：在 Linux Jenkins Agent 上创建 `.venv` 并升级 pip
  - `Install Dependencies`：安装 `requirements.txt`
  - `Run Tests`：执行 `pytest --html=reports/html/report.html --self-contained-html`
  - `Archive Reports`：归档 `reports/html/report.html` 和 `logs/system.log`
- 如果 `logs/system.log` 不存在，流水线会自动创建空文件，不会导致归档阶段失败

### 查看 HTML 测试报告

Jenkins 构建完成后，在构建详情页面打开 `Artifacts`，下载或查看：

```text
reports/html/report.html
```

## 第11阶段：DBC 协议解析系统

- `requirements.txt` 增加 `cantools`
- `dbc/smart_cockpit.dbc` 定义智能座舱 DBC 协议
- `app/can/dbc_manager.py` - 基于 cantools 的 DBC 加载、编码和解码管理器
- 支持 3 条 DBC 报文：
  - `DoorStatus`：CAN ID `0x100`，信号 `DoorOpen`，取值 `0/1`
  - `ACStatus`：CAN ID `0x200`，信号 `ACOn` 取值 `0/1`，`Temperature` 取值 `16-30`
  - `AudioStatus`：CAN ID `0x300`，信号 `Volume`，取值 `0-100`
- `DbcManager` 提供 `get_message_names()`、`encode_message()`、`decode_message()`、`get_message_by_frame_id()`
- `main.py` 增加 DBC 演示：编码/解码 `DoorStatus` 和 `ACStatus`
- `tests/test_dbc.py` 覆盖 DBC 加载、报文查询、三类报文 encode/decode 和异常场景

### 运行 DBC 测试

```bash
pytest tests/test_dbc.py
```

### Docker / docker-compose 验证

```bash
docker build -t smart-cockpit-test .
docker run --rm smart-cockpit-test
docker compose build
docker compose up
```

## 第12阶段：ECU 模拟器

- `app/can/ecu_simulator.py` - 基于 `VirtualCanManager` 和 `DbcManager` 的 ECU 模拟器
- 支持 3 个 ECU：
  - `DoorECU`：周期发送 `DoorStatus`
  - `ACECU`：周期发送 `ACStatus`
  - `AudioECU`：周期发送 `AudioStatus`
- 默认周期为 1 秒，使用后台线程周期发送 DBC 编码后的 CAN 报文
- 使用 `threading.Event` 实现优雅停止
- 支持信号读写：`set_signal()`、`get_signal()`
- 支持故障注入和清除：`timeout`、`invalid_data`、`offline`
- 支持 `get_status()` 查询 ECU 当前状态
- `main.py` 增加 ECU 模拟演示：启动 ECU、修改 `DoorOpen` 和 `Temperature`、注入并清除故障、停止 ECU

### 运行 ECU 模拟器测试

```bash
pytest tests/test_ecu_simulator.py
```

### 运行全部测试

```bash
pytest --html=reports/html/report.html --self-contained-html
```
