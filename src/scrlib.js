Chart.defaults.global.legend.labels.usePointStyle = true;

var startColor = "#00FFF0";
var endColor = "#000AFF";
var fontcolor = "#7F7E7F";
var linecolor = "#EDECEC";

var options_pie = {
        legend: {
            display: true,
            position: 'bottom',
            shape: "circle",
            align: 'center',
            labels: {
                fontColor: fontcolor
            }
        },
        title: {
            display: false,
            text: 'Bar Chart'
        },
    }
var options_doughnut =  {
        legend: {
            display: true,
            position: 'bottom',
            shape: "circle",
            align: 'center',
            labels: {
                fontColor: fontcolor
            },
        },
        title: {
            display: false,
            text: 'Bar Chart'
        },
        fontColor: fontcolor,
    }
var options_bar = {
    legend: {
        display: false
    },
    indexAxis: 'x',
    title: {
        display: false,
        text: 'Bar Chart'
    },
    scales: {
        yAxes: [{
            ticks: {
                beginAtZero: true,
                maxSteps: 10,
                fontColor: fontcolor,
                format: {
                    style: 'percent'
                }
            },
            gridLines: {
                color: linecolor,
                zeroLineColor: linecolor,
            },
        }],
        xAxes: [{
            gridLines: {
                color: linecolor,
                zeroLineColor: linecolor,
                display: false,
            },
            ticks: {
                        fontColor: fontcolor,
                        format: {
                    style: 'percent'
                }
                    }
      }],
    },
}
var options_horizontalBar = {
        legend: {
            display: false,
            labels: {
                fontColor: fontcolor
            }
        },
        title: {
            display: false,
        },
        scales: {
            xAxes: [{
                ticks: {
                    beginAtZero: true,
                    fontColor: fontcolor,
                },
                gridLines: {
                    color: linecolor,
                    zeroLineColor: linecolor,
                },
            }],
            yAxes: [{
                gridLines: {
                    color: linecolor,
                    zeroLineColor: linecolor,
                    display: false,
                },
                ticks: {
                        beginAtZero: true,
                        fontColor: fontcolor,
                    }
            }],
        },
    }
var options_line = {
elements: {
    point: {
      radius: 1,
      hoverRadius: 2, // ex.: to make it bigger when user hovers put larger number than radius.
    }
  },
        legend: {
            display: true,
            position: 'bottom',
            labels: {
                fontColor: fontcolor
            }
        },
        indexAxis: 'x',
        title: {
            display: false,
            text: 'Bar Chart'
        },
        fontColor: fontcolor,
    gridLines: {
            color: linecolor
    },
        scales: {
            yAxes: [{
                ticks: {
                    beginAtZero: true,
                    fontColor: fontcolor
                },
                gridLines: {
                    color: linecolor,
                    zeroLineColor: linecolor,
                }
            }],
            xAxes: [{
                gridLines: {
                    color: linecolor,
                    zeroLineColor: linecolor,
                },
                ticks: {
                        fontColor: fontcolor,
                    }
            }],
        }
    }
function create_options_bubble(style) {
    var options_bubble = {
        legend: {
            display: true,
            position: 'bottom',
            labels: {
                fontColor: fontcolor
            }
        },
        aspectRatio: 2.5,
        plugins: {
            title: {
                display: false,
                font: {size: 16, weight: 'bold'},
            },
        },
        title: {
            display:false
        },
       scales: {
        yAxes: [{
            gridLines: {
                color: linecolor,
                zeroLineColor: linecolor,
            },
            ticks: {
                        fontColor: fontcolor,
                    }
        }],
        xAxes: [{
            gridLines: {
                color: linecolor,
                zeroLineColor: linecolor,
            },
            ticks: {
                        fontColor: fontcolor,
                        callback: function(value, index, values) {
                        if (style == 'time') {
                            var date = new Date(value);
                            return date.toLocaleTimeString('it-IT');
                        }
                        if (style == 'date') {
                            var date = new Date(value);
                            return date.toLocaleDateString('en-GB');
                        }
                        if (style == 'datetime') {
                            var date = new Date(value);
                            return date.toLocaleString('en-GB');
                        }
                        else {
                            return value;
                        }
                        }


                    }
      }],
    },
    }
    return options_bubble;
}

function hex(c) {
  var s = "0123456789abcdef";
  var i = parseInt(c);

  if (i == 0 || isNaN(c))
    return "00";

  i = Math.round(Math.min(Math.max(0, i), 255));
  return s.charAt((i - i % 16) / 16) + s.charAt(i % 16);
}
function convertToHex(rgb) {
  return hex(rgb[0]) + hex(rgb[1]) + hex(rgb[2]);
}
function trim(s) {
  return (s.charAt(0) == '#') ? s.substring(1, 7) : s
}
function convertToRGB(hex) {
  var color = [];
  color[0] = parseInt((trim(hex)).substring(0, 2), 16);
  color[1] = parseInt((trim(hex)).substring(2, 4), 16);
  color[2] = parseInt((trim(hex)).substring(4, 6), 16);
  return color;
}
function generateColor(colorStart, colorEnd, colorCount) {
  var start = convertToRGB(colorStart);
  var end = convertToRGB(colorEnd);
  var len = colorCount;
  var alpha = 0.0;
  var saida = [];
  saida.push(colorEnd);
  for (var i = 0; i < len - 2; i++) {
    var c = [];
    alpha += (1.0 / len);
    c[0] = start[0] * alpha + (1 - alpha) * end[0];
    c[1] = start[1] * alpha + (1 - alpha) * end[1];
    c[2] = start[2] * alpha + (1 - alpha) * end[2];
    saida.push('#' + convertToHex(c).toString());
  }
  saida.push(colorStart);
  return saida;
}
var colors100 = generateColor(endColor, startColor, 100);

colors100 = ["#F5F5AE", "#FFB9CE", "#FFADF3", "#ABF6B5", "#8EF3E2", "#61C0FC"];

var options_array = [{id:'pie',options: options_pie},{id:'doughnut',options: options_doughnut},
{id:'bar',options: options_bar}, {id:'horizontalBar',options: options_horizontalBar}, {id:'line',options: options_line}];

export class Diagram {
    id
    type
    headers
    values
    values_x
    x_style
    chart

    constructor(id, type, headers, values, values_x = [], x_style = '') {
        this.id = id;
        this.type = type;
        this.headers = headers;
        this.values = values;
        this.values_x = values_x;
        this.x_style = x_style;
        this.analyse_data_line();
    }

    getId() {
        return this.id;
    }

    getType() {
        return this.type;
    }

    getHeaders() {
        return this.headers;
    }

    getValues() {
        return this.values;
    }

    getValues_x() {
        return this.values_x;
    }

    analyse_data_line() {

        if (this.type == 'line' || this.type == 'area') {

            var values_x = this.values_x;
            var values = [];
            for (var i = 0; i < this.values.length; i++) {
                var values_t = [];

                for (var j = 0; j < values_x.length; j++) {

                    var value = 'null';
                    for (var k = 0; k < this.values[i].length; k++) {
                        if (values_x[j] == this.values[i][k][0]) {
                        value = this.values[i][k][1];
                        break;
                        }

                    }

                    values_t.push(value);

                }

                for (var k = 0; k < values_t.length; k++) {
                        if (values_t[k] == 'null') {
                            if (k - 1 > -1) {
                                var flag = 0;
                                for (var t = k + 1; t < values_t.length; t++) {
                                    if (values_t[t] != 'null') {
                                        flag = 1;
                                        break;
                                    }
                                }
                                if (flag == 1) {
                                    if (values_t[k - 1] != 'null') {
                                        var r = (values_t[t] - values_t[k - 1]) / (t - (k - 1));
                                        values_t[k] = values_t[k - 1] + r;

                                    }



                                }


                            }

                        }
                    }



                values.push(values_t);

            }
            this.values = values;
        }
    }

    create_datasets(type) {
        var backgroundColors = colors100;
        var fill = false;
        if (this.type == 'area') {
            fill = true;
        }
        var datasets = [];
        var labels = this.headers;
        if (type == 'pie' || type == 'doughnut' || type == 'bar' || type == 'horizontalBar') {
         datasets = [{
            label: {
                display: true
            },
          pointRadius: 0,
            data: this.values,
            backgroundColor: backgroundColors,
            borderWidth: 0,
            borderColor: backgroundColors
        }];
    }
        else if (type == 'line') {
        var radius = 3;
        if (fill == true) {
            radius = 0;
        }
        for (let i = 0; i < this.values.length; i++) {

            datasets.push({
            label: this.headers[i],
            backgroundColor: backgroundColors[i],
            data: this.values[i],
            pointBackgroundColor: backgroundColors[i],
            borderColor: backgroundColors[i],
            fill: fill,
            pointRadius: 2,
            borderWidth: 2

        });
        }
    }
        else if (type == 'bubble') {
        for (let i = 0; i < this.values.length; i++) {
            var data = [];
            for (let j = 0; j < this.values[i].length; j++) {
                data.push({x: this.values[i][j][0], y:this.values[i][j][1], r:this.values[i][j][2]});
            }
            datasets.push({
            label: this.headers[i],
            backgroundColor: backgroundColors[i],
            data: data,
            borderColor: backgroundColors[i],
            borderWidth: 0
        });
        }
        }
        return datasets;
    }
    draw() {

        var element = document.getElementById(this.id);
        var type = this.type;
        if (this.type == 'area') {
            type = 'line';
        }
        var labels = this.headers;
        if (type == 'line') {
            labels = this.values_x;

        }
        var datasets = this.create_datasets(type);
        if (this.type == 'bubble') {
            var options = create_options_bubble(this.x_style);
        }
        else {
            var result_options = options_array.find(obj => obj.id === type);
            var options = result_options.options;
        }
        this.chart = new Chart(element, {
        'type': type,
        'data': {
            labels: labels,
            datasets: datasets
        },
        options: options
        });
    }
    update(values, values_x) {
        this.values = values;
        this.analyse_data_line();
        this.values_x = values_x;
        var element = document.getElementById(this.id);
        var type = this.type;
        var fill = false;
        if (this.type == 'area') {
            var type = 'line';
            fill = true;
        }
        var datasets = this.create_datasets(type);
        this.chart.data.datasets = datasets;
        this.chart.update();
    }

    add(header, value) {
        this.headers.push(header);
        this.values.push(value);
        this.analyse_data_line();
        this.chart.destroy();
        this.draw();
    }

    pop(index) {
        this.headers.splice(index - 1, 1);
        this.values.splice(index - 1, 1);
        this.chart.destroy();
        this.draw();
    }

    remove() {
        var element = document.getElementById(this.id);
        element.remove();
    }
}
