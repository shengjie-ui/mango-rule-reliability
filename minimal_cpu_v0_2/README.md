# 最小CPU复现包v0.2

复用Gemini的6道虚构题与24条固定模拟日志，接入正式使用的闭集解析函数和来源簇区间函数。只做软件回放，不调用模型，不证明真实模型效应或内部因果关系，不含标准PDF。尚未公开发布。

在本项目运行：`.venv\Scripts\python.exe -B 计划\阶段1失效分账_20261210\outputs\最小CPU复现包_v0_2\replay.py`。脱离项目可进入本目录运行`python -B replay.py`；需Python 3.10+和NumPy，未添加依赖。脚本只向标准输出打印结果，不创建缓存/模型文件。

`formal_parse.py`的parse_last、score、selfcheck逐字来自既有正式解析脚本，`answers.py`原样复制既有归一化模块；`formal_statistics.py`的intervals逐字来自正式统计脚本。MANIFEST记录来源/函数指纹，避免把草案自写解析器误称为正式口径。原Gemini包保持不变。

补测了裸候选末行、多答案行、结构格式与解析成功分离等边界。可解析率、严格正确率与人工语义标签分别报告。演示的3来源簇bootstrap区间只是固定合成样例，不能当作真实数据的检出力、跨种子效应或论文新增证据。

真实样本的分层加权分账另用Codex的analyze_annotations.py；须接收全240条完成标注。有限账本抽样的不确定性条件于既有输出总体；不能把来源簇、生成种子、模型权重当作额外独立农业事实。
