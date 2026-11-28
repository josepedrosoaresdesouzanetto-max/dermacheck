# Ambiente de execução

A inspeção encontrou o repositório privado em main e a árvore de trabalho limpa. O SHA local e o remoto eram ff65b5d51b8a397a315deeac70d7b46b5efc6c92. A branch feature/machine-learning foi criada a partir dessa referência. A validação do contrato reconciliou 10.015 linhas e os 50 testes anteriores passaram antes das alterações.

Windows NT 10.0.26300, Python 3.13.5, Git 2.53.0, Ryzen 5 5600X (6 núcleos e 12 processadores lógicos), 17.063.505.920 bytes de RAM e 361.332.850.688 bytes livres na inspeção. GPU detectada pelo Windows: AMD Radeon RX 6700 XT, driver 32.0.21045.29003. Os utilitários nvidia-smi, rocminfo e hipconfig não estavam no PATH. O experimento usa o backend CPU do OpenCV. Os indicadores de CUDA e OpenCL oferecidos pelo runtime ficam no registro de visão. Um driver gráfico instalado por si só não demonstra execução acelerada de uma rede específica.

Python base continha NumPy, Pandas, Pillow, Matplotlib e psutil. Criamos um ambiente virtual separado para o módulo. Scikit-learn fornece os classificadores, psutil mede a memória do processo, Matplotlib gera figuras estáticas e OpenCV DNN executa um ONNX com cerca de 5 MB de pesos. Os ZIPs locais têm 1.366.522.108 e 1.403.566.547 bytes. O módulo descompacta apenas os membros requeridos por batch.
