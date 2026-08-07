# 导入必要的模块
# sys: 用于处理系统参数和退出程序
# serial: 用于串口通信的核心库
# serial.tools.list_ports: 用于列出可用串口端口
import sys
import serial
import serial.tools.list_ports

# 从PyQt5导入GUI相关组件
# QApplication: PyQt应用程序的主入口
# QWidget: 基本窗口部件
# QVBoxLayout, QHBoxLayout: 垂直和水平布局管理器
# QLabel: 显示文本标签
# QPushButton: 按钮部件
# QTextEdit: 多行文本编辑框，用于显示输出
# QMessageBox: 消息对话框（虽导入但未使用，可能为备用）
# QComboBox: 下拉选择框
# QLineEdit: 单行文本输入框
# time: 用于时间相关操作，如超时等待
# QTimer: 定时器，用于周期性任务
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, \
    QMessageBox, QComboBox, QLineEdit
import time
import random
from PyQt5.QtCore import QTimer


# 定义SerialTool类，继承自QWidget，作为主窗口
class SerialTool(QWidget):
    def __init__(self):
        # 调用父类构造函数
        super().__init__()
        # 设置窗口标题
        self.setWindowTitle("串口读取工具")
        # 初始化串口对象为None
        self.ser = None
        # 创建定时器，用于周期性读取串口数据
        self.timer = QTimer()
        # 连接定时器的timeout信号到读取数据的方法
        self.timer.timeout.connect(self.read_serial_data)
        # 初始化用户界面
        self.init_ui()

    def init_ui(self):
        # 创建主布局：垂直布局
        main_layout = QVBoxLayout()

        # 第一行布局：端口选择、刷新按钮、波特率选择、打开串口按钮
        row1 = QHBoxLayout()
        # 添加“端口”标签
        row1.addWidget(QLabel("端口"))
        # 创建端口下拉框
        self.port_combo = QComboBox()
        # 初始刷新可用端口
        self.refresh_ports()
        row1.addWidget(self.port_combo)
        # 创建刷新按钮
        self.refresh_btn = QPushButton("刷新")
        # 连接刷新按钮的点击信号到刷新端口方法
        self.refresh_btn.clicked.connect(self.refresh_ports)
        row1.addWidget(self.refresh_btn)
        # 添加“波特率”标签
        row1.addWidget(QLabel("波特率"))
        # 创建波特率下拉框，并添加常见选项
        self.baudrate_combo = QComboBox()
        self.baudrate_combo.addItems(["9600", "19200", "38400", "57600", "115200"])
        # 设置下拉框为可编辑模式，允许用户输入自定义波特率
        self.baudrate_combo.setEditable(True)
        # 设置默认波特率为19200
        self.baudrate_combo.setCurrentText('19200')  # 默认19200
        row1.addWidget(self.baudrate_combo)
        # 创建打开串口按钮
        self.open_btn = QPushButton("打开串口")
        # 连接按钮点击到打开串口方法
        self.open_btn.clicked.connect(self.open_serial)
        row1.addWidget(self.open_btn)
        # 将第一行布局添加到主布局
        main_layout.addLayout(row1)

        # 第二行布局：SN码输入框、写入按钮、读取按钮
        row2 = QHBoxLayout()
        # 添加“SN码:”标签
        row2.addWidget(QLabel("SN码:"))
        # 创建SN码输入框
        self.vehicle_sn_edit = QLineEdit()
        # 设置输入框占位符提示
        self.vehicle_sn_edit.setPlaceholderText("请输入20位SN码")
        row2.addWidget(self.vehicle_sn_edit)
        # 创建写入SN码按钮
        self.write_vehicle_btn = QPushButton("写入整车SN码")
        # 连接按钮点击到写入SN码方法
        self.write_vehicle_btn.clicked.connect(self.write_vehicle_sn)
        row2.addWidget(self.write_vehicle_btn)
        # 创建读取SN码按钮
        self.read_vehicle_btn = QPushButton("读取整车SN码")
        # 连接按钮点击到读取SN码方法
        self.read_vehicle_btn.clicked.connect(self.read_vehicle_sn)
        row2.addWidget(self.read_vehicle_btn)
        # 将第二行布局添加到主布局
        main_layout.addLayout(row2)

        # 第三行布局：国家选择 + 清除显示
        row3 = QHBoxLayout()

        row3.addWidget(QLabel("国家"))

        self.country_combo = QComboBox()
        self.country_combo.addItems([
            "选择国家",
            "US",
            "RU",
            "CN",
            "EU",
            "SE",
            "DE",
            "AT",
            "IT",
            "NL"
        ])

        row3.addWidget(self.country_combo)

        # 留一点空白
        row3.addSpacing(20)

        # 清除显示按钮
        self.clear_btn = QPushButton("清除显示")
        self.clear_btn.clicked.connect(self.clear_display)
        row3.addWidget(self.clear_btn,1)

        # 把按钮推到左边，右侧留空
        row3.addStretch()

        main_layout.addLayout(row3)

        # 第四行：显示区文本编辑框
        # 创建结果显示文本框
        self.result_text = QTextEdit()
        # 设置为只读模式
        self.result_text.setReadOnly(True)
        # 添加到主布局
        main_layout.addWidget(self.result_text)

        # 设置主窗口的布局
        self.setLayout(main_layout)

    def refresh_ports(self):
        # 打印调试信息（可选，用于控制台输出）
        print("刷新按钮被点击了")
        # 清空端口下拉框
        self.port_combo.clear()
        # 获取可用串口列表
        ports = serial.tools.list_ports.comports()
        # 添加每个端口到下拉框
        for port in ports:
            self.port_combo.addItem(port.device)
        # 如果无端口，添加提示项
        if not ports:
            self.port_combo.addItem("无可用串口")

    def open_serial(self):
        """打开串口的方法"""
        try:
            # 获取当前选择的端口
            port = self.port_combo.currentText()
            # 获取当前选择的波特率，并转换为整数
            baudrate = int(self.baudrate_combo.currentText())

            # 创建并打开串口连接，超时设置为0.1秒
            self.ser = serial.Serial(port, baudrate, timeout=0.1)
            # 在显示区追加成功消息
            self.result_text.append(f"串口已打开: {port} {baudrate}")
            # 更改按钮文本为“关闭串口”
            self.open_btn.setText("关闭串口")
            # 断开当前点击信号，并重新连接到关闭串口方法
            self.open_btn.clicked.disconnect()
            self.open_btn.clicked.connect(self.close_serial)
        except Exception as e:
            # 如果打开失败，在显示区追加错误消息
            self.result_text.append(f"打开串口失败: {e}")

    def close_serial(self):
        """关闭串口的方法"""
        # 检查串口是否存在且已打开
        if self.ser and self.ser.is_open:
            # 关闭串口
            self.ser.close()
            # 在显示区追加关闭消息
            self.result_text.append("串口已关闭")
            # 更改按钮文本回“打开串口”
            self.open_btn.setText("打开串口")
            # 断开当前点击信号，并重新连接到打开串口方法
            self.open_btn.clicked.disconnect()
            self.open_btn.clicked.connect(self.open_serial)

    def read_serial_data(self):
        """周期性读取串口数据的方法，由定时器调用"""
        # 检查串口是否存在、已打开且有待读取数据
        if self.ser and self.ser.is_open and self.ser.in_waiting:
            try:
                # 读取所有待处理数据
                data = self.ser.read(self.ser.in_waiting)
                if data:
                    # 将数据转换为大写HEX字符串（以空格分隔）
                    hex_data = data.hex(' ').upper()
                    # 在显示区追加HEX数据
                    self.result_text.append(f"接收: {hex_data}")

                    # 尝试将数据解码为ASCII，并显示（忽略错误）
                    try:
                        ascii_data = data.decode('ascii', errors='ignore')
                        if ascii_data.strip():  # 如果非空
                            self.result_text.append(f"ASCII: {ascii_data}")
                    except:
                        pass  # 如果解码失败，忽略
            except Exception as e:
                # 如果读取失败，在显示区追加错误消息
                self.result_text.append(f"读取数据失败: {e}")

    def read_vehicle_sn(self):
        """读取整车SN码的方法"""
        # 检查串口是否打开
        if not self.ser or not self.ser.is_open:
            self.result_text.append("串口未打开！")
            return
        try:
            # 定义读取指令字节
            data = b'\x53\x29\x7C\xAC'
            # 发送读取指令
            self.ser.write(data)
            # 在显示区追加发送的HEX数据
            self.result_text.append(f"发送: {data.hex(' ').upper()}")

            # 初始化缓冲区用于接收数据
            buffer = b''
            # 设置超时时间为2秒
            timeout = 2  # 超时时间（秒）
            start_time = time.time()
            # 循环等待数据直到超时
            while time.time() - start_time < timeout:
                if self.ser.in_waiting:  # 如果有新数据
                    # 追加读取的数据到缓冲区
                    buffer += self.ser.read(self.ser.in_waiting)
                    # 查找数据包起始标志'\x64\x29'
                    start_idx = buffer.find(b'\x64\x29')
                    if start_idx != -1:
                        # 查找结束标志'\x9B'
                        end_idx = buffer.find(b'\x9B', start_idx)
                        if end_idx != -1:
                            # 提取完整数据包
                            packet = buffer[start_idx:end_idx + 1]
                            # 将包转换为HEX字符串
                            sn_hex = packet.hex(' ').upper()
                            # 在显示区追加接收的HEX数据
                            self.result_text.append(f"接收: {sn_hex}")

                            # 检查包长度是否足够提取SN
                            if len(packet) >= 20:
                                # 提取第4到20字节（索引3:20）
                                ascii_bytes = packet[3:20]
                                # 解码为ASCII字符串（忽略错误）
                                ascii_str = ascii_bytes.decode('ascii', errors='ignore')
                                # 在显示区追加ASCII SN
                                self.result_text.append(f"整车SN(ASCII)：{ascii_str}")

                                # 将读取的SN设置到输入框
                                self.vehicle_sn_edit.setText(ascii_str)

                                # 追加成功消息
                                self.result_text.append("SN读取成功！")
                            else:
                                # 如果长度不足，追加错误消息
                                self.result_text.append("数据包长度不足，无法提取SN")
                            return  # 成功后退出方法
            # 如果超时，追加超时消息
            self.result_text.append("未收到有效数据包")
        except Exception as e:
            # 如果异常，追加通讯异常消息
            self.result_text.append(f"通讯异常: {e}")

    def clear_display(self):
        # 清除显示区的所有文本
        self.result_text.clear()

    def write_vehicle_sn(self):
        """写入整车SN码的方法 - 将20位SN码转换成ASCII码并加上固定包头，然后通过串口发送"""
        # 获取输入框中的17位SN
        raw_sn = self.vehicle_sn_edit.text().strip()
        country=self.country_combo.currentText()
        if country == "选择国家":
            self.result_text.append("请先选择国家！！！")
            return
        if len(raw_sn)!=17:
            self.result_text.append("请输入读取到的17位SN！")
            return
        country=self.country_combo.currentText()
        send_sn=raw_sn[:8]+country+raw_sn[10:]+f"{random.randint(0,999):03d}"
        self.result_text.append(f"原始SN: {raw_sn}")
        self.result_text.append(f"发送SN: {send_sn}")
        sn_ascii=send_sn.encode('ascii')

        # 定义固定包头字节数组
        header = bytearray([0x52, 0x16, 0x14])

        # 组合数据：包头 + SN ASCII
        data = header + sn_ascii

        # 计算校验和：所有字节求和，取低8位
        checksum = sum(data) & 0xFF
        # 将校验和格式化为两位HEX字符串（用于显示）
        checksum_hex = f"{checksum:02X}"

        # 完整数据包：数据 + 校验和字节 + 固定尾部0xAD
        full_data = data + bytearray([checksum, 0xAD])

        try:
            # 检查串口是否打开
            if not self.ser or not self.ser.is_open:
                self.result_text.append("串口未打开！")
                return

            # 发送完整数据包
            self.ser.write(full_data)

            # 在显示区追加发送细节
            self.result_text.append(f"固定包头: {header.hex(' ').upper()}")
            self.result_text.append(f"SN码ASCII: {sn_ascii.hex(' ').upper()}")
            self.result_text.append(f"校验值(HEX): {checksum_hex}")
            self.result_text.append(f"完整数据包: {full_data.hex(' ').upper()}")
            self.result_text.append("数据已通过串口发送！")

            # 追加成功消息
            self.result_text.append("SN写入成功！")

        except Exception as e:
            # 如果发送失败，追加错误消息
            self.result_text.append(f"发送失败: {e}")


# 主函数：启动PyQt应用程序
def main():
    # 创建应用程序实例
    app = QApplication(sys.argv)
    # 创建SerialTool窗口实例
    win = SerialTool()
    # 显示窗口
    win.show()
    # 进入应用程序事件循环，并退出时返回状态码
    sys.exit(app.exec_())


# 如果是直接运行脚本，调用main函数
if __name__ == "__main__":
    main()