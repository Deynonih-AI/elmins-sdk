#include <QApplication>
#include <QFile>
#include <QIcon>
#include "ui/MainWindow.h"

int main(int argc, char* argv[]) {
    QApplication app(argc, argv);
    app.setWindowIcon(QIcon(":/icons/app_icon.svg"));

    QFile qssFile(":/styles/dark_telemetry.qss");
    if (qssFile.open(QFile::ReadOnly)) {
        app.setStyleSheet(QString::fromUtf8(qssFile.readAll()));
    }

    MainWindow w;
    w.show();
    return app.exec();
}